"""Robust statistical outlier screening using IQR and modified Z-score (MAD)."""
from __future__ import annotations

import numpy as np


def flag_outliers_iqr_mad(values: list[float], mad_threshold: float = 3.5) -> dict:
    arr = np.asarray(values, dtype=float)
    if len(arr) < 4:
        return {"outlier_indices": [], "count": 0, "iqr_bounds": None}
    q1, q3 = np.percentile(arr, [25, 75])
    iqr = max(float(q3 - q1), 1e-9)
    low, high = float(q1 - 1.5 * iqr), float(q3 + 1.5 * iqr)
    iqr_mask = (arr < low) | (arr > high)

    med = float(np.median(arr))
    mad = max(float(np.median(np.abs(arr - med))), 1e-9)
    mod_z = 0.6745 * (arr - med) / mad
    mad_mask = np.abs(mod_z) > mad_threshold

    combined = np.where(iqr_mask & mad_mask)[0].tolist()
    return {
        "outlier_indices": [int(i) for i in combined],
        "count": len(combined),
        "iqr_bounds": [round(low, 3), round(high, 3)],
    }
