"""Split-conformal empirical prediction intervals for energy forecasts."""
from __future__ import annotations

import numpy as np


def conformal_intervals(cal_true, cal_pred, future_pred, coverage: float = 0.90) -> list[dict]:
    abs_err = np.abs(np.asarray(cal_true, dtype=float) - np.asarray(cal_pred, dtype=float))
    q = float(np.quantile(abs_err, min(0.99, max(0.5, coverage)))) if len(abs_err) else 0.0
    out = []
    for p in future_pred:
        pf = float(p)
        out.append({
            "predicted_kwh": round(pf, 2),
            "lower_kwh": round(max(0.0, pf - q), 2),
            "upper_kwh": round(pf + q, 2),
            "half_width_kwh": round(q, 2),
        })
    return out
