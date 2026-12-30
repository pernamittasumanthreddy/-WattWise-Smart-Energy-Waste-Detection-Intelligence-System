"""Time-series energy reading resampling utilities."""
from __future__ import annotations

import pandas as pd

RULE_MAP = {
    "15min": "15min",
    "hour": "h",
    "day": "D",
    "week": "W",
    "month": "ME",
}


def resample_readings(records: list[dict], granularity: str = "day") -> list[dict]:
    if not records:
        return []
    rule = RULE_MAP.get(granularity, "D")
    df = pd.DataFrame(records)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    grouped = df.set_index("timestamp")["kwh"].astype(float).resample(rule).agg(["sum", "mean", "count"])
    grouped = grouped[grouped["count"] > 0]
    return [
        {
            "period": ts.isoformat(),
            "total_kwh": round(float(row["sum"]), 3),
            "avg_kwh": round(float(row["mean"]), 3),
            "count": int(row["count"]),
        }
        for ts, row in grouped.iterrows()
    ]
