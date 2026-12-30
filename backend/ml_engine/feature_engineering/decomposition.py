"""Simple additive trend / seasonal / residual decomposition."""
from __future__ import annotations

import numpy as np
import pandas as pd


def decompose_additive(values: list[float], period: int = 24) -> dict:
    arr = np.asarray(values, dtype=float)
    n = len(arr)
    if n < period * 2:
        return {"trend": arr.tolist(), "seasonal": [0.0] * n, "residual": [0.0] * n}
    s = pd.Series(arr)
    trend = s.rolling(period, center=True, min_periods=1).mean().to_numpy()
    detrended = arr - trend
    seasonal_pattern = np.array([np.mean(detrended[i::period]) for i in range(period)])
    seasonal_pattern -= np.mean(seasonal_pattern)
    seasonal = np.resize(seasonal_pattern, n)
    residual = arr - trend - seasonal
    return {
        "trend": [round(float(x), 4) for x in trend],
        "seasonal": [round(float(x), 4) for x in seasonal],
        "residual": [round(float(x), 4) for x in residual],
    }
