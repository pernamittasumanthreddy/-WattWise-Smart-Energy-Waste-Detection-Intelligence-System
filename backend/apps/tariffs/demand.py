"""Utility peak-demand charge calculator."""
from __future__ import annotations


def calculate_demand_charge(kw_series: list[float], charge_per_kw: float) -> dict:
    peak_kw = max((max(0.0, float(v)) for v in kw_series), default=0.0)
    rate = max(0.0, float(charge_per_kw or 0.0))
    return {
        "peak_kw": round(peak_kw, 2),
        "charge_per_kw": round(rate, 2),
        "demand_charge": round(peak_kw * rate, 2),
    }
