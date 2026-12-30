"""Equipment duty-cycle and utilization calculations."""
from __future__ import annotations


def compute_duty_cycle(actual_kwh: float, rated_power_kw: float, period_hours: float) -> dict:
    actual = max(float(actual_kwh or 0.0), 0.0)
    rated = max(float(rated_power_kw or 0.0), 0.0)
    hours = max(float(period_hours or 0.0), 0.0)
    max_possible = rated * hours
    if max_possible <= 0:
        return {"utilization_pct": 0.0, "max_possible_kwh": 0.0, "status": "unknown"}
    pct = (actual / max_possible) * 100.0
    status = "overloaded" if pct > 100.0 else "high" if pct >= 75.0 else "normal" if pct >= 20.0 else "low"
    return {
        "actual_kwh": round(actual, 2),
        "max_possible_kwh": round(max_possible, 2),
        "utilization_pct": round(pct, 2),
        "status": status,
    }
