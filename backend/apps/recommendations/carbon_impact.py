"""Avoided Scope 2 emissions helper for recommendations."""
from __future__ import annotations

from apps.buildings.carbon import estimate_emissions_co2e


def estimate_recommendation_carbon_savings(kwh_savings: float, region: str = "global_avg") -> dict:
    return estimate_emissions_co2e(max(0.0, float(kwh_savings or 0.0)), region=region)
