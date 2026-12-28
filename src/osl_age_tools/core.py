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
) -> DoseRateResult:
    """Sum dose-rate components after efficiency/attenuation corrections.

    The alpha component is scaled by the a-value (alpha efficiency) and its
    attenuation factor; beta and gamma are scaled by their attenuation
    factors (e.g. for grain size / etching / water content, as calculated by
    the user or a dose-rate model). Cosmic dose is added unattenuated.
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
