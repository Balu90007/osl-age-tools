"""Transparent luminescence (OSL) age and dose-rate calculations."""

from .core import (
    WATER_ATTENUATION_COEFFICIENTS,
    AgeResult,
    DoseRateResult,
    dose_rate,
    luminescence_age,
    water_attenuation,
)

__all__ = [
    "WATER_ATTENUATION_COEFFICIENTS",
    "AgeResult",
    "DoseRateResult",
    "dose_rate",
    "luminescence_age",
    "water_attenuation",
]
__version__ = "0.2.0"
