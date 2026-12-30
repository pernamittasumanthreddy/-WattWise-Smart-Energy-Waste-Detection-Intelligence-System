from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from ml_engine.feature_engineering import build_anomaly_features
from ml_engine.model_registry import save_model_artifact
from ml_engine.preprocessing import clean_energy_dataframe


def _severity_from_deviation(norm_score: float, dev_pct: float, is_off_hours: bool) -> str:
    if norm_score >= 0.85 or (dev_pct >= 120 and is_off_hours) or dev_pct >= 180:
        return "critical"
    if norm_score >= 0.7 or dev_pct >= 80:
        return "high"
    if norm_score >= 0.55 or dev_pct >= 40:
        return "medium"
    return "low"


def _build_diagnostic_indicators(row: pd.Series) -> list[str]:
    """Return understandable diagnostic context. Explicitly NOT causal proof."""
    indicators = []
    obs = float(row["kwh"])
    base = max(float(row["rolling_mean_24"]), 0.01)
    dev_pct = ((obs - base) / base) * 100.0

    if abs(dev_pct) >= 25:
        direction = "above" if dev_pct > 0 else "below"
        indicators.append(
            f"Reading is {abs(dev_pct):.1f}% {direction} the trailing 24-interval rolling average ({base:.2f} kWh)."
        )
    if int(row.get("is_operating_hours", 1)) == 0 and obs > base * 1.1:
        indicators.append(
            "Occurred outside scheduled operating hours while exceeding baseline load (diagnostic context)."
        )
    if int(row.get("is_weekend", 0)) == 1 and obs > base * 1.15:
        indicators.append("Weekend consumption is elevated relative to recent rolling history.")
    hour = int(row.get("hour", 0))
    if hour >= 22 or hour <= 5:
        indicators.append(f"Overnight window ({hour:02d}:00 UTC) typically has lower base load.")
    std = float(row.get("rolling_std_24", 0.0))
    if std > 0.1:
        z = (obs - base) / std
        if abs(z) >= 2.0:
            indicators.append(f"Standardized deviation z-score is {z:.2f} vs recent window variability.")
    if not indicators:
        indicators.append("Multivariate feature combination isolated early by Isolation Forest relative to peer readings.")
    return indicators


def fit_and_detect_anomalies(
    df: pd.DataFrame,
    contamination: float = 0.06,
    random_state: int = 42,
) -> dict:
    """Train IsolationForest on cleaned energy readings and return flagged anomalies + metadata."""
    cleaned = clean_energy_dataframe(df)
    if len(cleaned) < 12:
        return {
            "anomalies": [],
            "analyzed_rows": len(cleaned),
            "version": None,
            "artifact_path": "",
            "feature_columns": [],
            "metrics": {"note": "Insufficient rows (need >= 12) for Isolation Forest."},
        }

    feat_df, feature_cols = build_anomaly_features(cleaned)
    X = feat_df[feature_cols].fillna(0.0).to_numpy(dtype=float)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = IsolationForest(
        n_estimators=150,
        contamination=contamination,
        random_state=random_state,
        n_jobs=1,
    )
    model.fit(X_scaled)
    preds = model.predict(X_scaled)  # -1 = anomaly, 1 = normal
    raw_scores = model.decision_function(X_scaled)  # lower = more anomalous

    # Normalize score to [0, 1] where higher = more anomalous
    min_s, max_s = float(np.min(raw_scores)), float(np.max(raw_scores))
    denom = max(max_s - min_s, 1e-6)
    norm_scores = 1.0 - (raw_scores - min_s) / denom

    version = f"if-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
    artifact_path = save_model_artifact(
        {"model": model, "scaler": scaler, "feature_columns": feature_cols, "version": version},
        f"{version}.joblib",
    )

    anomalies = []
    for idx in np.where(preds == -1)[0]:
        row = feat_df.iloc[idx]
        obs = float(row["kwh"])
        base = max(float(row["rolling_mean_24"]), 0.01)
        dev_pct = round(((obs - base) / base) * 100.0, 1)
        n_score = round(float(norm_scores[idx]), 4)
        is_off = int(row.get("is_operating_hours", 1)) == 0
        severity = _severity_from_deviation(n_score, dev_pct, is_off)
        indicators = _build_diagnostic_indicators(row)
        direction = "spike" if obs >= base else "unusual drop"
        summary = f"Unusual consumption {direction}: {obs:.2f} kWh vs {base:.2f} kWh baseline ({dev_pct:+.1f}%)"

        anomalies.append(
            {
                "reading_id": int(row["id"]) if "id" in row and pd.notna(row["id"]) else None,
                "building_id": int(row["building_id"]),
                "floor_id": int(row["floor_id"]) if "floor_id" in row and pd.notna(row["floor_id"]) else None,
                "zone_id": int(row["zone_id"]) if "zone_id" in row and pd.notna(row["zone_id"]) else None,
                "equipment_id": int(row["equipment_id"]) if "equipment_id" in row and pd.notna(row["equipment_id"]) else None,
                "detected_at": pd.to_datetime(row["timestamp"], utc=True).to_pydatetime(),
                "observed_kwh": round(obs, 2),
                "baseline_kwh": round(base, 2),
                "deviation_pct": dev_pct,
                "anomaly_score": n_score,
                "raw_model_score": round(float(raw_scores[idx]), 4),
                "severity": severity,
                "summary": summary[:300],
                "contributing_indicators": indicators,
                "is_synthetic": bool(row.get("is_synthetic", False)),
            }
        )

    return {
        "anomalies": anomalies,
        "analyzed_rows": len(cleaned),
        "flagged_count": len(anomalies),
        "version": version,
        "artifact_path": artifact_path,
        "feature_columns": feature_cols,
        "hyperparameters": {"n_estimators": 150, "contamination": contamination, "random_state": random_state},
        "metrics": {
            "analyzed_rows": len(cleaned),
            "flagged_count": len(anomalies),
            "flagged_ratio_pct": round(len(anomalies) / max(len(cleaned), 1) * 100.0, 2),
        },
    }
