"""Scope 2 electricity CO2e emissions estimator."""
from __future__ import annotations

DEFAULT_FACTOR_KG_PER_KWH = 0.42
REGIONAL_FACTORS_KG_PER_KWH = {
    "global_avg": 0.42,
    "us_avg": 0.39,
    "eu_avg": 0.25,
    "india_avg": 0.71,
    "low_carbon_grid": 0.08,
}


def estimate_emissions_co2e(kwh: float, factor_kg_per_kwh: float | None = None, region: str = "global_avg") -> dict:
    energy = max(float(kwh or 0.0), 0.0)
    factor = (
        float(factor_kg_per_kwh)
        if factor_kg_per_kwh is not None
        else REGIONAL_FACTORS_KG_PER_KWH.get(region, DEFAULT_FACTOR_KG_PER_KWH)
    )
    kg = energy * factor
    return {
        "kwh": round(energy, 2),
        "factor_kg_per_kwh": factor,
        "emissions_kg_co2e": round(kg, 2),
        "emissions_tons_co2e": round(kg / 1000.0, 4),
    }
