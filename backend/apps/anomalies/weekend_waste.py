"""Weekday vs weekend excess consumption estimator."""
from __future__ import annotations

import numpy as np


def analyze_weekend_excess(weekday_kwh: list[float], weekend_kwh: list[float], expected_ratio: float = 0.30) -> dict:
    wd_avg = float(np.mean(weekday_kwh)) if weekday_kwh else 0.0
    wk_avg = float(np.mean(weekend_kwh)) if weekend_kwh else 0.0
    expected = wd_avg * expected_ratio
    excess_per_interval = max(0.0, wk_avg - expected)
    return {
        "weekday_avg_kwh": round(wd_avg, 2),
        "weekend_avg_kwh": round(wk_avg, 2),
        "expected_weekend_kwh": round(expected, 2),
        "excess_kwh_total": round(excess_per_interval * len(weekend_kwh), 2),
        "flagged": excess_per_interval > max(1.0, expected * 0.25),
    }
