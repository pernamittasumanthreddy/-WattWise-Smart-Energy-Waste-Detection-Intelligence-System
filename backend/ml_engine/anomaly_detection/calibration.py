"""Anomaly score threshold calibration using labeled analyst feedback."""
from __future__ import annotations

import numpy as np


def calibrate_f1_threshold(scores: list[float], labels: list[int], steps: int = 21) -> dict:
    s = np.asarray(scores, dtype=float)
    y = np.asarray(labels, dtype=int)
    if len(s) == 0 or len(np.unique(y)) < 2:
        return {"best_threshold": 0.65, "best_f1": 0.0, "precision": 0.0, "recall": 0.0}
    best = {"best_threshold": 0.65, "best_f1": -1.0, "precision": 0.0, "recall": 0.0}
    for thr in np.linspace(float(s.min()), float(s.max()), steps):
        pred = (s >= thr).astype(int)
        tp = int(np.sum((pred == 1) & (y == 1)))
        fp = int(np.sum((pred == 1) & (y == 0)))
        fn = int(np.sum((pred == 0) & (y == 1)))
        prec = tp / max(tp + fp, 1)
        rec = tp / max(tp + fn, 1)
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        if f1 > best["best_f1"]:
            best = {
                "best_threshold": round(float(thr), 4),
                "best_f1": round(f1, 4),
                "precision": round(prec, 4),
                "recall": round(rec, 4),
            }
    return best
