"""Waste finding priority scoring utility."""
from __future__ import annotations


def score_waste_finding(excess_kwh: float, tariff_rate: float, confirmed: bool = False) -> dict:
    cost = max(0.0, float(excess_kwh)) * max(0.0, float(tariff_rate))
    base = cost * (1.35 if confirmed else 1.0)
    level = "critical" if base >= 500 else "high" if base >= 150 else "medium" if base >= 40 else "low"
    return {
        "estimated_cost": round(cost, 2),
        "priority_score": round(base, 2),
        "priority_level": level,
    }
