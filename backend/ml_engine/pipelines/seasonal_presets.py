"""Seasonal load multiplier presets for clearly labeled synthetic datasets."""
from __future__ import annotations

SEASONAL_FACTORS = {
    "winter": {"hvac": 1.18, "lighting": 1.15, "other": 1.00},
    "spring": {"hvac": 0.92, "lighting": 0.98, "other": 1.00},
    "summer": {"hvac": 1.32, "lighting": 0.90, "other": 1.02},
    "autumn": {"hvac": 0.96, "lighting": 1.05, "other": 1.00},
}


def get_seasonal_multiplier(month: int, category: str = "hvac") -> float:
    if month in (12, 1, 2):
        season = "winter"
    elif month in (3, 4, 5):
        season = "spring"
    elif month in (6, 7, 8):
        season = "summer"
    else:
        season = "autumn"
    return SEASONAL_FACTORS[season].get(category, SEASONAL_FACTORS[season]["other"])
