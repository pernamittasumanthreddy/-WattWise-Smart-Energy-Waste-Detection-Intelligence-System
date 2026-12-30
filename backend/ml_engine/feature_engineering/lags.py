"""Strictly past-shifted lag and rolling feature builder."""
from __future__ import annotations

import pandas as pd


def build_lag_matrix(series: list[float], lags: tuple[int, ...] = (1, 2, 24)) -> pd.DataFrame:
    df = pd.DataFrame({"target": pd.Series(series, dtype=float)})
    for lag in lags:
        df[f"lag_{lag}"] = df["target"].shift(lag)
    df["rolling_mean_past_6"] = df["target"].shift(1).rolling(6, min_periods=1).mean()
    return df.dropna().reset_index(drop=True)
