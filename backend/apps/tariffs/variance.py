"""Utility bill variance decomposition into volume and rate effects."""
from __future__ import annotations


def decompose_bill_variance(base_kwh: float, base_rate: float, actual_kwh: float, actual_rate: float) -> dict:
    base_cost = base_kwh * base_rate
    actual_cost = actual_kwh * actual_rate
    volume_effect = (actual_kwh - base_kwh) * base_rate
    rate_effect = (actual_rate - base_rate) * actual_kwh
    return {
        "base_cost": round(base_cost, 2),
        "actual_cost": round(actual_cost, 2),
        "total_variance": round(actual_cost - base_cost, 2),
        "volume_effect": round(volume_effect, 2),
        "rate_effect": round(rate_effect, 2),
    }
