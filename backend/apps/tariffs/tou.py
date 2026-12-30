"""Time-of-Use (ToU) electricity cost calculation utility."""
from __future__ import annotations


def calculate_tou_cost(
    hourly_readings: list[dict],
    peak_rate: float,
    off_peak_rate: float,
    peak_start_hour: int = 9,
    peak_end_hour: int = 20,
) -> dict:
    peak_kwh = 0.0
    off_kwh = 0.0
    for r in hourly_readings:
        h = int(r["hour"])
        kwh = max(0.0, float(r["kwh"]))
        if peak_start_hour <= h < peak_end_hour:
            peak_kwh += kwh
        else:
            off_kwh += kwh
    peak_cost = peak_kwh * peak_rate
    off_cost = off_kwh * off_peak_rate
    return {
        "peak_kwh": round(peak_kwh, 2),
        "off_peak_kwh": round(off_kwh, 2),
        "peak_cost": round(peak_cost, 2),
        "off_peak_cost": round(off_cost, 2),
        "total_cost": round(peak_cost + off_cost, 2),
    }
