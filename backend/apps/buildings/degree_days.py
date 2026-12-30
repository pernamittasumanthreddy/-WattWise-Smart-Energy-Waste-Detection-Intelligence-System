"""Heating & Cooling Degree Days (HDD/CDD) from locally supplied temperatures."""
from __future__ import annotations


def calculate_degree_days(daily_avg_temps_c: list[float], base_temp_c: float = 18.0) -> dict:
    hdd = sum(max(0.0, base_temp_c - float(t)) for t in daily_avg_temps_c)
    cdd = sum(max(0.0, float(t) - base_temp_c) for t in daily_avg_temps_c)
    return {
        "days": len(daily_avg_temps_c),
        "base_temp_c": base_temp_c,
        "hdd": round(hdd, 2),
        "cdd": round(cdd, 2),
    }
