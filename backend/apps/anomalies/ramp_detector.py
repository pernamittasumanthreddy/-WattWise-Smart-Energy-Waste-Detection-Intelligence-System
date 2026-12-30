"""Consecutive interval ramp-rate spike detector."""
from __future__ import annotations


def detect_ramp_spikes(values: list[float], max_jump_kwh: float = 20.0) -> list[dict]:
    events = []
    for idx in range(1, len(values)):
        delta = float(values[idx]) - float(values[idx - 1])
        if abs(delta) >= max_jump_kwh:
            events.append({
                "index": idx,
                "previous_kwh": round(float(values[idx - 1]), 2),
                "current_kwh": round(float(values[idx]), 2),
                "delta_kwh": round(delta, 2),
                "direction": "up" if delta > 0 else "down",
            })
    return events
