"""Variance-based feature screening utility."""
from __future__ import annotations

import pandas as pd


def drop_low_variance_features(df: pd.DataFrame, columns: list[str], min_var: float = 1e-6) -> list[str]:
    kept = []
    for col in columns:
        if col in df.columns and float(df[col].astype(float).var(ddof=0)) > min_var:
            kept.append(col)
    return kept
