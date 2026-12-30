import numpy as np
import pandas as pd


def clean_energy_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Reproducible preprocessing: UTC timestamps, dedup, numeric coercion, missing imputation."""
    if df.empty:
        return df.copy()

    out = df.copy()
    out["timestamp"] = pd.to_datetime(out["timestamp"], utc=True, errors="coerce")
    out = out.dropna(subset=["timestamp"])

    out["kwh"] = pd.to_numeric(out["kwh"], errors="coerce")
    out = out.dropna(subset=["kwh"])
    # Reject implausible negatives
    out = out[out["kwh"] >= 0]

    # Sort chronologically and deduplicate per scope
    dedup_cols = [c for c in ["building_id", "zone_id", "equipment_id", "timestamp"] if c in out.columns]
    out = out.sort_values("timestamp").drop_duplicates(subset=dedup_cols, keep="last")

    # Fill isolated numeric gaps in optional telemetry columns with median
    for col in ["voltage", "current", "power_kw", "power_factor", "temperature_c"]:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
            if out[col].notna().any():
                out[col] = out[col].fillna(out[col].median())

    return out.reset_index(drop=True)


def time_based_split(df: pd.DataFrame, train_ratio: float = 0.8):
    """Strict chronological train/test split to prevent data leakage."""
    ordered = df.sort_values("timestamp").reset_index(drop=True)
    split_idx = int(len(ordered) * train_ratio)
    split_idx = max(1, min(split_idx, len(ordered) - 1))
    return ordered.iloc[:split_idx].copy(), ordered.iloc[split_idx:].copy()


def clip_training_outliers(series: pd.Series, iqr_multiplier: float = 3.5) -> pd.Series:
    """Gentle outlier validation for regression training (does NOT drop anomaly eval rows)."""
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = max(q3 - q1, 1e-6)
    upper = q3 + iqr_multiplier * iqr
    lower = max(0.0, q1 - iqr_multiplier * iqr)
    return np.clip(series, lower, upper)
