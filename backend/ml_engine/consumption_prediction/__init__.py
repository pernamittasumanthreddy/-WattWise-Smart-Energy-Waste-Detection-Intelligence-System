from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression

from ml_engine.evaluation import regression_metrics
from ml_engine.feature_engineering import BUILDING_TYPE_ENCODING, build_prediction_features
from ml_engine.model_registry import save_model_artifact
from ml_engine.preprocessing import clean_energy_dataframe, clip_training_outliers, time_based_split


def _aggregate_hourly_building(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate readings to uniform hourly consumption per building for forecasting."""
    cleaned = clean_energy_dataframe(df)
    if cleaned.empty:
        return cleaned
    cleaned["ts_hour"] = pd.to_datetime(cleaned["timestamp"], utc=True).dt.floor("h")
    agg = (
        cleaned.groupby("ts_hour", as_index=False)
        .agg(
            kwh=("kwh", "sum"),
            is_synthetic=("is_synthetic", "max") if "is_synthetic" in cleaned.columns else ("kwh", lambda s: False),
        )
        .rename(columns={"ts_hour": "timestamp"})
        .sort_values("timestamp")
        .reset_index(drop=True)
    )
    if "building_type" in cleaned.columns:
        agg["building_type"] = cleaned["building_type"].iloc[0]
    if "operating_start_hour" in cleaned.columns:
        agg["operating_start_hour"] = cleaned["operating_start_hour"].iloc[0]
    if "operating_end_hour" in cleaned.columns:
        agg["operating_end_hour"] = cleaned["operating_end_hour"].iloc[0]
    return agg


def train_and_compare_regressors(df: pd.DataFrame, building_name: str = "Building") -> dict:
    """Train LinearRegression, RandomForest, and GradientBoosting on a strict time-based split."""
    hourly = _aggregate_hourly_building(df)
    if len(hourly) < 20:
        # Fallback baseline when historical data is sparse
        avg = float(hourly["kwh"].mean()) if len(hourly) else 10.0
        now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
        forecasts = [
            {
                "horizon": "next_day",
                "target_timestamp": now + timedelta(hours=h),
                "predicted_kwh": round(avg, 2),
                "lower_bound_kwh": round(avg * 0.85, 2),
                "upper_bound_kwh": round(avg * 1.15, 2),
            }
            for h in range(1, 25)
        ]
        return {
            "fallback": True,
            "note": f"Only {len(hourly)} hourly intervals available for {building_name}; using rolling mean baseline.",
            "models": [],
            "best_model_type": None,
            "evaluation_rows": [],
            "forecasts": forecasts,
        }

    feat_df, feature_cols = build_prediction_features(hourly)
    train_df, test_df = time_based_split(feat_df, train_ratio=0.8)

    X_train = train_df[feature_cols].to_numpy(dtype=float)
    y_train = clip_training_outliers(train_df["kwh"]).to_numpy(dtype=float)
    X_test = test_df[feature_cols].to_numpy(dtype=float)
    y_test = test_df["kwh"].to_numpy(dtype=float)

    candidates = [
        ("linear_regression", "Linear Regression Baseline", LinearRegression()),
        (
            "random_forest",
            "Random Forest Regressor",
            RandomForestRegressor(n_estimators=120, max_depth=12, random_state=42, n_jobs=1),
        ),
        (
            "gradient_boosting",
            "Gradient Boosting Regressor",
            GradientBoostingRegressor(n_estimators=120, learning_rate=0.08, max_depth=4, random_state=42),
        ),
    ]

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    trained_results = []
    best = None

    for model_type, label, estimator in candidates:
        estimator.fit(X_train, y_train)
        preds_test = np.maximum(0.0, estimator.predict(X_test))
        metrics = regression_metrics(y_test, preds_test)
        version = f"{model_type[:2]}-{stamp}"
        artifact_path = save_model_artifact(
            {"model": estimator, "feature_columns": feature_cols, "version": version, "model_type": model_type},
            f"{version}.joblib",
        )
        entry = {
            "model_type": model_type,
            "name": f"{label} ({building_name})",
            "version": version,
            "artifact_path": artifact_path,
            "metrics": metrics,
            "feature_columns": feature_cols,
            "training_rows": len(train_df),
            "test_rows": len(test_df),
            "estimator": estimator,
            "preds_test": preds_test,
        }
        trained_results.append(entry)
        if best is None or metrics["rmse"] < best["metrics"]["rmse"]:
            best = entry

    # Evaluation series (actual vs predicted on held-out time split)
    eval_rows = []
    tail_idx = list(range(max(0, len(test_df) - 48), len(test_df)))
    for i in tail_idx:
        eval_rows.append(
            {
                "horizon": "evaluation",
                "target_timestamp": pd.to_datetime(test_df.iloc[i]["timestamp"], utc=True).to_pydatetime(),
                "predicted_kwh": round(float(best["preds_test"][i]), 2),
                "actual_kwh": round(float(y_test[i]), 2),
                "lower_bound_kwh": round(max(0.0, float(best["preds_test"][i]) - best["metrics"]["rmse"]), 2),
                "upper_bound_kwh": round(float(best["preds_test"][i]) + best["metrics"]["rmse"], 2),
            }
        )

    # Multi-horizon recursive forecasting (next day hourly, next week daily, next month weekly)
    best_model = best["estimator"]
    rmse = float(best["metrics"]["rmse"])
    history_kwh = list(hourly["kwh"].astype(float).values)
    last_ts = pd.to_datetime(hourly["timestamp"].iloc[-1], utc=True).to_pydatetime()
    b_type_enc = BUILDING_TYPE_ENCODING.get(str(hourly.get("building_type", pd.Series(["office"])).iloc[0]), 1)
    start_h = int(hourly["operating_start_hour"].iloc[0]) if "operating_start_hour" in hourly.columns else 8
    end_h = int(hourly["operating_end_hour"].iloc[0]) if "operating_end_hour" in hourly.columns else 19

    def _predict_next_hour(ts_target: datetime, hist: list[float]) -> float:
        h = ts_target.hour
        dow = ts_target.weekday()
        dom = ts_target.day
        mo = ts_target.month
        is_wknd = 1 if dow >= 5 else 0
        season = {12: 0, 1: 0, 2: 0, 3: 1, 4: 1, 5: 1, 6: 2, 7: 2, 8: 2, 9: 3, 10: 3, 11: 3}[mo]
        in_op = 1 if (start_h <= h < end_h and not is_wknd) else 0
        lag1 = hist[-1]
        lag24 = hist[-24] if len(hist) >= 24 else hist[0]
        r6 = float(np.mean(hist[-6:]))
        r24 = float(np.mean(hist[-24:]))
        vec = np.array(
            [[
                h, dow, dom, mo, is_wknd, season,
                np.sin(2 * np.pi * h / 24.0), np.cos(2 * np.pi * h / 24.0),
                np.sin(2 * np.pi * dow / 7.0), np.cos(2 * np.pi * dow / 7.0),
                b_type_enc, in_op, lag1, lag24, r6, r24,
            ]],
            dtype=float,
        )
        return max(0.0, float(best_model.predict(vec)[0]))

    forecasts = []
    # Next day (24 hourly predictions)
    roll_hist = list(history_kwh)
    hourly_future = []
    for step in range(1, 24 * 7 + 1):
        ts_t = last_ts + timedelta(hours=step)
        pred = _predict_next_hour(ts_t, roll_hist)
        roll_hist.append(pred)
        hourly_future.append((ts_t, pred))
        if step <= 24:
            forecasts.append(
                {
                    "horizon": "next_day",
                    "target_timestamp": ts_t,
                    "predicted_kwh": round(pred, 2),
                    "actual_kwh": None,
                    "lower_bound_kwh": round(max(0.0, pred - rmse), 2),
                    "upper_bound_kwh": round(pred + rmse, 2),
                }
            )

    # Next week (7 daily totals)
    for d in range(7):
        chunk = hourly_future[d * 24 : (d + 1) * 24]
        day_total = sum(p for _, p in chunk)
        day_rmse = rmse * np.sqrt(24)
        forecasts.append(
            {
                "horizon": "next_week",
                "target_timestamp": chunk[0][0].replace(hour=0, minute=0, second=0, microsecond=0),
                "predicted_kwh": round(day_total, 2),
                "actual_kwh": None,
                "lower_bound_kwh": round(max(0.0, day_total - day_rmse), 2),
                "upper_bound_kwh": round(day_total + day_rmse, 2),
            }
        )

    # Next month (4 weekly totals extrapolated from weekly predicted average)
    weekly_total = sum(p for _, p in hourly_future)
    for w in range(1, 5):
        ts_w = (last_ts + timedelta(days=w * 7)).replace(hour=0, minute=0, second=0, microsecond=0)
        adj = weekly_total * (1.0 + (w - 2.5) * 0.015)
        w_rmse = rmse * np.sqrt(24 * 7)
        forecasts.append(
            {
                "horizon": "next_month",
                "target_timestamp": ts_w,
                "predicted_kwh": round(adj, 2),
                "actual_kwh": None,
                "lower_bound_kwh": round(max(0.0, adj - w_rmse), 2),
                "upper_bound_kwh": round(adj + w_rmse, 2),
            }
        )

    # Strip live sklearn estimators from serialized summary
    models_meta = [
        {k: v for k, v in m.items() if k not in ("estimator", "preds_test")}
        for m in trained_results
    ]
    return {
        "fallback": False,
        "models": models_meta,
        "best_model_type": best["model_type"],
        "best_model_version": best["version"],
        "best_metrics": best["metrics"],
        "evaluation_rows": eval_rows,
        "forecasts": forecasts,
        "is_synthetic_basis": bool(hourly["is_synthetic"].any()) if "is_synthetic" in hourly.columns else False,
    }
