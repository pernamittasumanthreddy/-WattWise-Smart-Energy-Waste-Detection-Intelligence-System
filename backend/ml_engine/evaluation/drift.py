"""Statistical drift monitoring comparing baseline vs recent energy readings."""
from __future__ import annotations

import numpy as np


def compute_psi(reference: np.ndarray, current: np.ndarray, bins: int = 8) -> float:
    """Population Stability Index (PSI) between two 1D distributions with adaptive binning."""
    ref = np.asarray(reference, dtype=float)
    cur = np.asarray(current, dtype=float)
    if len(ref) < 5 or len(cur) < 5:
        return 0.0

    effective_bins = max(3, min(bins, len(cur) // 15))
    quantiles = np.linspace(0.0, 1.0, effective_bins + 1)
    edges = np.unique(np.quantile(ref, quantiles))
    if len(edges) < 3:
        return 0.0

    edges[0] = -np.inf
    edges[-1] = np.inf
    ref_counts, _ = np.histogram(ref, bins=edges)
    cur_counts, _ = np.histogram(cur, bins=edges)

    # Laplace smoothing prevents empty-bin inflation on moderate sample sizes
    ref_pct = (ref_counts + 0.5) / (len(ref) + 0.5 * len(ref_counts))
    cur_pct = (cur_counts + 0.5) / (len(cur) + 0.5 * len(cur_counts))
    psi = float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))
    return round(max(0.0, psi), 4)


def detect_consumption_drift(reference_values, current_values) -> dict:
    ref = np.asarray(reference_values, dtype=float)
    cur = np.asarray(current_values, dtype=float)
    if len(ref) < 10 or len(cur) < 10:
        return {
            "status": "insufficient_data",
            "psi": 0.0,
            "reference_count": int(len(ref)),
            "current_count": int(len(cur)),
            "reference_mean": round(float(np.mean(ref)), 3) if len(ref) else 0.0,
            "current_mean": round(float(np.mean(cur)), 3) if len(cur) else 0.0,
            "mean_shift_pct": 0.0,
            "std_ratio": 1.0,
            "retrain_recommended": False,
        }

    ref_mean = float(np.mean(ref))
    cur_mean = float(np.mean(cur))
    ref_std = max(float(np.std(ref)), 1e-6)
    cur_std = float(np.std(cur))

    mean_shift_pct = ((cur_mean - ref_mean) / max(abs(ref_mean), 1e-6)) * 100.0
    std_ratio = cur_std / ref_std
    psi = compute_psi(ref, cur)

    if psi >= 0.25 or abs(mean_shift_pct) >= 25.0:
        status = "significant_drift"
        retrain = True
    elif psi >= 0.10 or abs(mean_shift_pct) >= 12.0:
        status = "moderate_drift"
        retrain = False
    else:
        status = "stable"
        retrain = False

    return {
        "status": status,
        "psi": psi,
        "reference_count": int(len(ref)),
        "current_count": int(len(cur)),
        "reference_mean": round(ref_mean, 3),
        "current_mean": round(cur_mean, 3),
        "mean_shift_pct": round(mean_shift_pct, 2),
        "std_ratio": round(std_ratio, 3),
        "retrain_recommended": retrain,
    }
