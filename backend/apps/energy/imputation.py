"""Missing-value imputation helpers for energy time-series."""
from __future__ import annotations

import pandas as pd


def impute_missing_series(values: list[float | None], method: str = "linear") -> dict:
    s = pd.Series(values, dtype="float64")
    missing_before = int(s.isna().sum())
    if missing_before == 0 or s.notna().sum() == 0:
        return {"values": [None if pd.isna(v) else float(v) for v in s], "imputed_count": 0}
    if method == "median":
        filled = s.fillna(s.median())
    else:
        filled = s.interpolate(method="linear", limit_direction="both")
        filled = filled.fillna(s.median())
    return {
        "values": [round(float(v), 4) for v in filled.tolist()],
        "imputed_count": missing_before,
        "method": method,
    }
