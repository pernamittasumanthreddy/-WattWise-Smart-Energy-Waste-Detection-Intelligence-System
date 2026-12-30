"""Baseload vs variable operational energy separation helper."""
from __future__ import annotations

import numpy as np


def separate_baseload(values: list[float], percentile: float = 10.0) -> dict:
    if not values:
        return {"baseload_per_interval": 0.0, "baseload_total_kwh": 0.0, "variable_kwh": 0.0, "baseload_share_pct": 0.0}
    arr = np.maximum(0.0, np.asarray(values, dtype=float))
    base = float(np.percentile(arr, percentile))
    total = float(np.sum(arr))
    base_total = float(np.sum(np.minimum(arr, base)))
    variable = max(0.0, total - base_total)
    share = (base_total / total * 100.0) if total > 0 else 0.0
    return {
        "baseload_per_interval": round(base, 3),
        "baseload_total_kwh": round(base_total, 2),
        "variable_kwh": round(variable, 2),
        "baseload_share_pct": round(share, 1),
    }
