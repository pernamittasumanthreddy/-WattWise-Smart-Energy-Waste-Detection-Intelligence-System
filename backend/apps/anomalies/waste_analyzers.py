"""Specialized energy waste pattern scoring analyzers."""
from __future__ import annotations

import numpy as np


def analyze_overnight_ratio(daytime_kwh: list[float], overnight_kwh: list[float], warn_ratio: float = 0.45) -> dict:
    day_avg = float(np.mean(daytime_kwh)) if daytime_kwh else 0.0
    night_avg = float(np.mean(overnight_kwh)) if overnight_kwh else 0.0
    ratio = (night_avg / day_avg) if day_avg > 0 else 0.0
    return {
        "daytime_avg_kwh": round(day_avg, 2),
        "overnight_avg_kwh": round(night_avg, 2),
        "night_to_day_ratio": round(ratio, 3),
        "is_excessive": ratio >= warn_ratio,
    }
