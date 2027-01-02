"""Core calculations for luminescence dating.

Age (ka) = equivalent dose De (Gy) / environmental dose rate (Gy/ka).
Uncertainties are propagated in quadrature, assuming independent errors.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class AgeResult:
    age_ka: float
    uncertainty_ka: float
    relative_uncertainty_percent: float


# Water-content attenuation coefficients (Zimmerman, 1971; Aitken, 1985):
# wet dose rate = dry dose rate / (1 + k * W), where W is the mass of
# water divided by the dry mass of sediment (0.15 means 15%).
WATER_ATTENUATION_COEFFICIENTS = {"alpha": 1.50, "beta": 1.25, "gamma": 1.14}


def water_attenuation(water_content: float) -> dict[str, float]:
    """Return alpha/beta/gamma attenuation factors for a water content.

    ``water_content`` is W, the mass of water divided by the dry mass
    (0.15 for 15%), following Zimmerman (1971) as summarised in
    Aitken (1985). Each factor is ``1 / (1 + k * W)`` with k = 1.50
    (alpha), 1.25 (beta) and 1.14 (gamma). Multiply a dry component
    dose rate by its factor to get the wet (in-situ) component.
    Cosmic dose rate is not attenuated by water in this formulation.
    """
    if water_content < 0:
        raise ValueError("water content cannot be negative")
    return {
        name: 1.0 / (1.0 + k * water_content)
        for name, k in WATER_ATTENUATION_COEFFICIENTS.items()
    }


@dataclass(frozen=True)
class DoseRateResult:
    total_gy_per_ka: float
    uncertainty_gy_per_ka: float
    components_gy_per_ka: dict[str, float]


def luminescence_age(
    equivalent_dose_gy: float,
    equivalent_dose_uncertainty_gy: float,
    dose_rate_gy_per_ka: float,
    dose_rate_uncertainty_gy_per_ka: float,
) -> AgeResult:
    """Return luminescence age and 1-sigma uncertainty in ka."""
    if equivalent_dose_gy < 0:
        raise ValueError("equivalent dose cannot be negative")
    if dose_rate_gy_per_ka <= 0:
        raise ValueError("dose rate must be positive")
    if equivalent_dose_uncertainty_gy < 0 or dose_rate_uncertainty_gy_per_ka < 0:
        raise ValueError("uncertainties cannot be negative")

    age = equivalent_dose_gy / dose_rate_gy_per_ka
    if equivalent_dose_gy == 0:
        rel = dose_rate_uncertainty_gy_per_ka / dose_rate_gy_per_ka
    else:
        rel = math.hypot(
            equivalent_dose_uncertainty_gy / equivalent_dose_gy,
            dose_rate_uncertainty_gy_per_ka / dose_rate_gy_per_ka,
        )
    return AgeResult(age, age * rel, rel * 100.0)


def dose_rate(
    alpha_gy_per_ka: float = 0.0,
    beta_gy_per_ka: float = 0.0,
    gamma_gy_per_ka: float = 0.0,
    cosmic_gy_per_ka: float = 0.0,
    *,
    a_value: float = 0.04,
    alpha_attenuation: float = 1.0,
    beta_attenuation: float = 1.0,
    gamma_attenuation: float = 1.0,
    alpha_uncertainty: float = 0.0,
    beta_uncertainty: float = 0.0,
    gamma_uncertainty: float = 0.0,
    cosmic_uncertainty: float = 0.0,
    water_content: float | None = None,
) -> DoseRateResult:
    """Sum dose-rate components after efficiency/attenuation corrections.

    The alpha component is scaled by the a-value (alpha efficiency) and its
    attenuation factor; beta and gamma are scaled by their attenuation
    factors (e.g. for grain size / etching, as calculated by the user or a
    dose-rate model). If ``water_content`` (W, water mass / dry mass) is
    given, the Zimmerman (1971) water-attenuation factors from
    :func:`water_attenuation` are applied on top of the explicit factors,
    so do not also fold water into those factors. Cosmic dose is added
    unattenuated. Uncertainty in the water content itself is not
    propagated; fold it into the component uncertainties if needed.
    Component uncertainties are scaled by the same factors and combined in
    quadrature.
    """
    values = [alpha_gy_per_ka, beta_gy_per_ka, gamma_gy_per_ka, cosmic_gy_per_ka]
    if any(v < 0 for v in values):
        raise ValueError("dose-rate components cannot be negative")
    if not 0 <= a_value <= 1:
        raise ValueError("a-value must be between 0 and 1")
    for name, f in [("alpha", alpha_attenuation), ("beta", beta_attenuation),
                    ("gamma", gamma_attenuation)]:
        if not 0 <= f <= 1:
            raise ValueError(f"{name} attenuation factor must be between 0 and 1")

    if water_content is not None:
        wet = water_attenuation(water_content)
        alpha_attenuation *= wet["alpha"]
        beta_attenuation *= wet["beta"]
        gamma_attenuation *= wet["gamma"]

    components = {
        "alpha": a_value * alpha_attenuation * alpha_gy_per_ka,
        "beta": beta_attenuation * beta_gy_per_ka,
        "gamma": gamma_attenuation * gamma_gy_per_ka,
        "cosmic": cosmic_gy_per_ka,
    }
    uncertainty = math.sqrt(
        (a_value * alpha_attenuation * alpha_uncertainty) ** 2
        + (beta_attenuation * beta_uncertainty) ** 2
        + (gamma_attenuation * gamma_uncertainty) ** 2
        + cosmic_uncertainty ** 2
    )
    return DoseRateResult(sum(components.values()), uncertainty, components)
