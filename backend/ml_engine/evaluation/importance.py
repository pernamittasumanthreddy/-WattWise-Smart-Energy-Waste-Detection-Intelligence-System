"""Normalized feature importance ranking utility."""
from __future__ import annotations

import numpy as np


def rank_feature_importances(feature_names: list[str], raw_importances: list[float]) -> list[dict]:
    arr = np.maximum(0.0, np.asarray(raw_importances, dtype=float))
    total = float(np.sum(arr))
    norm = (arr / total) if total > 0 else np.zeros_like(arr)
    items = [
        {"feature": name, "importance": round(float(w), 4), "importance_pct": round(float(w) * 100.0, 2)}
        for name, w in zip(feature_names, norm)
    ]
    items.sort(key=lambda x: x["importance"], reverse=True)
    return items
