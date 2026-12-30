"""Rolling Z-score statistical anomaly detector baseline."""
from __future__ import annotations

import numpy as np
import pandas as pd


def detect_rolling_zscore(values: list[float], window: int = 12, threshold: float = 2.8) -> list[int]:
    if len(values) < window + 1:
        return []
    s = pd.Series(values, dtype=float)
    mean = s.shift(1).rolling(window, min_periods=3).mean()
    std = s.shift(1).rolling(window, min_periods=3).std().replace(0.0, np.nan)
    z = (s - mean) / std
    return [int(i) for i in np.where(z.abs() > threshold)[0].tolist()]
