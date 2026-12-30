import numpy as np
import pandas as pd

BUILDING_TYPE_ENCODING = {
    "residential": 0,
    "office": 1,
    "commercial": 2,
    "educational": 3,
    "hospital": 4,
    "industrial": 5,
}

EQUIPMENT_CATEGORY_ENCODING = {
    "lighting": 0,
    "fan": 1,
    "computer": 2,
    "refrigerator": 3,
    "air_conditioner": 4,
    "pump": 5,
    "elevator": 6,
    "industrial_motor": 7,
    "other": 8,
}


def _season_code(month: pd.Series) -> pd.Series:
    # 0=winter, 1=spring, 2=summer, 3=autumn
    return month.map(
        {12: 0, 1: 0, 2: 0, 3: 1, 4: 1, 5: 1, 6: 2, 7: 2, 8: 2, 9: 3, 10: 3, 11: 3}
    ).fillna(0).astype(int)


def build_anomaly_features(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Build diagnostic features for Isolation Forest anomaly detection."""
    out = df.sort_values("timestamp").copy()
    ts = pd.to_datetime(out["timestamp"], utc=True)

    out["hour"] = ts.dt.hour
    out["day_of_week"] = ts.dt.dayofweek
    out["is_weekend"] = (out["day_of_week"] >= 5).astype(int)
    out["month"] = ts.dt.month
    out["season"] = _season_code(out["month"])

    def _num_series(col, default=0):
        if col in out.columns:
            return pd.to_numeric(out[col], errors="coerce").fillna(default)
        return pd.Series([default] * len(out), index=out.index)

    out["building_enc"] = _num_series("building_id", 0).astype(int)
    out["zone_enc"] = _num_series("zone_id", 0).astype(int)

    if "equipment_category" in out.columns:
        out["equip_cat_enc"] = out["equipment_category"].map(EQUIPMENT_CATEGORY_ENCODING).fillna(8).astype(int)
    else:
        out["equip_cat_enc"] = 8

    # Operating hours indicator
    start_h = _num_series("operating_start_hour", 8)
    end_h = _num_series("operating_end_hour", 19)
    if "operates_weekends" in out.columns:
        operates_wknd = out["operates_weekends"].fillna(False).astype(bool)
    else:
        operates_wknd = pd.Series([False] * len(out), index=out.index)
    in_hours = (out["hour"] >= start_h) & (out["hour"] < end_h)
    out["is_operating_hours"] = np.where((out["is_weekend"] == 1) & (~operates_wknd), 0, in_hours.astype(int))

    # Rolling historical baseline (shift(1) or centered-free trailing window to avoid future peek)
    group_key = "building_id" if "building_id" in out.columns else None
    if group_key:
        grp = out.groupby(group_key)["kwh"]
        out["rolling_mean_24"] = grp.transform(lambda s: s.rolling(24, min_periods=1).mean())
        out["rolling_std_24"] = grp.transform(lambda s: s.rolling(24, min_periods=2).std()).fillna(0.0)
    else:
        out["rolling_mean_24"] = out["kwh"].rolling(24, min_periods=1).mean()
        out["rolling_std_24"] = out["kwh"].rolling(24, min_periods=2).std().fillna(0.0)

    out["deviation_from_mean"] = out["kwh"] - out["rolling_mean_24"]
    out["deviation_ratio"] = out["deviation_from_mean"] / np.maximum(out["rolling_mean_24"], 0.5)

    feature_cols = [
        "hour",
        "day_of_week",
        "is_weekend",
        "month",
        "season",
        "building_enc",
        "zone_enc",
        "equip_cat_enc",
        "is_operating_hours",
        "kwh",
        "rolling_mean_24",
        "rolling_std_24",
        "deviation_from_mean",
    ]
    return out, feature_cols


def build_prediction_features(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Build strictly past-looking lag & calendar features for regression models."""
    out = df.sort_values("timestamp").reset_index(drop=True).copy()
    ts = pd.to_datetime(out["timestamp"], utc=True)

    out["hour"] = ts.dt.hour
    out["day_of_week"] = ts.dt.dayofweek
    out["day_of_month"] = ts.dt.day
    out["month"] = ts.dt.month
    out["is_weekend"] = (out["day_of_week"] >= 5).astype(int)
    out["season"] = _season_code(out["month"])

    # Cyclical encodings
    out["hour_sin"] = np.sin(2 * np.pi * out["hour"] / 24.0)
    out["hour_cos"] = np.cos(2 * np.pi * out["hour"] / 24.0)
    out["dow_sin"] = np.sin(2 * np.pi * out["day_of_week"] / 7.0)
    out["dow_cos"] = np.cos(2 * np.pi * out["day_of_week"] / 7.0)

    b_type = out.get("building_type", pd.Series(["office"] * len(out)))
    out["building_type_enc"] = b_type.map(BUILDING_TYPE_ENCODING).fillna(1).astype(int)

    start_h = pd.to_numeric(out["operating_start_hour"], errors="coerce").fillna(8) if "operating_start_hour" in out.columns else 8
    end_h = pd.to_numeric(out["operating_end_hour"], errors="coerce").fillna(19) if "operating_end_hour" in out.columns else 19
    out["is_operating_hours"] = ((out["hour"] >= start_h) & (out["hour"] < end_h) & (out["is_weekend"] == 0)).astype(int)

    # Past-only lags (strictly shifted!)
    out["lag_1"] = out["kwh"].shift(1)
    out["lag_24"] = out["kwh"].shift(min(24, max(1, len(out) // 4)))
    out["rolling_mean_prev_6"] = out["kwh"].shift(1).rolling(6, min_periods=1).mean()
    out["rolling_mean_prev_24"] = out["kwh"].shift(1).rolling(24, min_periods=1).mean()

    for col in ["lag_1", "lag_24", "rolling_mean_prev_6", "rolling_mean_prev_24"]:
        out[col] = out[col].bfill().fillna(out["kwh"].median() if len(out) else 0.0)

    feature_cols = [
        "hour",
        "day_of_week",
        "day_of_month",
        "month",
        "is_weekend",
        "season",
        "hour_sin",
        "hour_cos",
        "dow_sin",
        "dow_cos",
        "building_type_enc",
        "is_operating_hours",
        "lag_1",
        "lag_24",
        "rolling_mean_prev_6",
        "rolling_mean_prev_24",
    ]
    return out, feature_cols
