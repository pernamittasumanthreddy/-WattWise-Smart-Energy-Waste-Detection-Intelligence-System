"""Inverse-RMSE weighted regressor ensemble blender."""
from __future__ import annotations

import numpy as np


def blend_predictions(model_outputs: list[dict]) -> dict:
    if not model_outputs:
        return {"weights": {}, "blended": []}
    inv = np.array([1.0 / max(float(m["rmse"]), 1e-6) for m in model_outputs], dtype=float)
    weights = inv / np.sum(inv)
    mat = np.vstack([np.asarray(m["preds"], dtype=float) for m in model_outputs])
    blended = np.sum(weights[:, None] * mat, axis=0)
    return {
        "weights": {m["name"]: round(float(w), 4) for m, w in zip(model_outputs, weights)},
        "blended": [round(float(v), 3) for v in blended],
    }
