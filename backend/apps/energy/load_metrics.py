"""Load factor and peak-to-average ratio helpers."""
from __future__ import annotations

import numpy as np


def compute_load_factor(values: list[float]) -> dict:
    if not values:
        return {"avg_kwh": 0.0, "peak_kwh": 0.0, "load_factor": 0.0, "peak_to_avg_ratio": 0.0}
    arr = np.asarray(values, dtype=float)
    avg_v = float(np.mean(arr))
    peak_v = float(np.max(arr))
    if peak_v <= 0:
        return {"avg_kwh": 0.0, "peak_kwh": 0.0, "load_factor": 0.0, "peak_to_avg_ratio": 0.0}
    lf = avg_v / peak_v
    p2a = (peak_v / avg_v) if avg_v > 0 else 0.0
    return {
        "avg_kwh": round(avg_v, 3),
        "peak_kwh": round(peak_v, 3),
        "load_factor": round(lf, 3),
        "peak_to_avg_ratio": round(p2a, 3),
    }
