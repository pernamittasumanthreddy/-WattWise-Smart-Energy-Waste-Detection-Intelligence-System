"""Extended forecast accuracy and residual bias diagnostics."""
from __future__ import annotations

import numpy as np


def extended_regression_metrics(y_true, y_pred) -> dict:
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    err = yp - yt
    medae = float(np.median(np.abs(err)))
    bias = float(np.mean(err))
    denom = np.maximum((np.abs(yt) + np.abs(yp)) / 2.0, 1e-6)
    smape = float(np.mean(np.abs(err) / denom) * 100.0)
    return {
        "medae": round(medae, 4),
        "smape_pct": round(smape, 2),
        "mean_bias": round(bias, 4),
    }
