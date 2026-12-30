"""Energy consumption data-quality scoring module.

Evaluates stored readings across completeness, timestamp regularity,
duplicate rate, non-positive values, and IQR outlier prevalence.
"""
from __future__ import annotations

import numpy as np


def compute_data_quality_score(readings_qs) -> dict:
    rows = list(
        readings_qs.values(
            "building_id",
            "zone_id",
            "equipment_id",
            "timestamp",
            "kwh",
            "voltage",
            "current",
            "power_factor",
        ).order_by("timestamp")
    )
    total = len(rows)
    if total == 0:
        return {
            "total_readings": 0,
            "quality_score": 0.0,
            "grade": "N/A",
            "completeness_pct": 0.0,
            "duplicate_rate_pct": 0.0,
            "outlier_rate_pct": 0.0,
            "negative_or_zero_count": 0,
            "large_gap_count": 0,
            "issues": ["No readings available for evaluation."],
        }

    # Optional electrical telemetry completeness
    opt_present = sum(
        1 for r in rows if r["voltage"] is not None or r["current"] is not None or r["power_factor"] is not None
    )
    completeness_pct = (opt_present / total) * 100.0

    # Duplicate detection per (building, zone, equipment, timestamp)
    seen = set()
    dups = 0
    for r in rows:
        key = (r["building_id"], r["zone_id"], r["equipment_id"], r["timestamp"])
        if key in seen:
            dups += 1
        else:
            seen.add(key)
    dup_rate_pct = (dups / total) * 100.0

    # kWh sanity & IQR outliers
    kwh_vals = np.array([float(r["kwh"]) for r in rows], dtype=float)
    neg_or_zero = int(np.sum(kwh_vals <= 0))
    if len(kwh_vals) >= 4:
        q1, q3 = np.percentile(kwh_vals, [25, 75])
        iqr = max(float(q3 - q1), 1e-6)
        upper = q3 + 3.0 * iqr
        lower = max(0.0, q1 - 3.0 * iqr)
        outliers = int(np.sum((kwh_vals > upper) | (kwh_vals < lower)))
    else:
        outliers = 0
    outlier_rate_pct = (outliers / total) * 100.0

    # Gap detection across sorted building timestamps (> 6 hours between consecutive readings)
    large_gaps = 0
    prev_ts = None
    for r in rows:
        ts = r["timestamp"]
        if prev_ts is not None:
            delta_h = (ts - prev_ts).total_seconds() / 3600.0
            if delta_h > 6.0:
                large_gaps += 1
        prev_ts = ts

    # Weighted 0–100 score
    score = 100.0
    score -= min(25.0, dup_rate_pct * 2.5)
    score -= min(20.0, (neg_or_zero / total) * 100.0 * 2.0)
    score -= min(20.0, outlier_rate_pct * 1.5)
    score -= min(15.0, (100.0 - completeness_pct) * 0.15)
    score -= min(15.0, large_gaps * 1.5)
    score = round(max(0.0, min(100.0, score)), 1)

    if score >= 90:
        grade = "A"
    elif score >= 80:
        grade = "B"
    elif score >= 65:
        grade = "C"
    elif score >= 50:
        grade = "D"
    else:
        grade = "F"

    issues = []
    if dups > 0:
        issues.append(f"{dups} duplicate timestamp record(s) detected.")
    if neg_or_zero > 0:
        issues.append(f"{neg_or_zero} zero or negative kWh reading(s) detected.")
    if outliers > 0:
        issues.append(f"{outliers} statistical IQR outlier(s) detected ({outlier_rate_pct:.1f}%).")
    if large_gaps > 0:
        issues.append(f"{large_gaps} time gap(s) exceeding 6 hours detected.")
    if completeness_pct < 80.0:
        issues.append(f"Optional voltage/current/PF telemetry present in only {completeness_pct:.1f}% of rows.")
    if not issues:
        issues.append("No data-quality defects detected.")

    return {
        "total_readings": total,
        "quality_score": score,
        "grade": grade,
        "completeness_pct": round(completeness_pct, 1),
        "duplicate_rate_pct": round(dup_rate_pct, 2),
        "outlier_rate_pct": round(outlier_rate_pct, 2),
        "negative_or_zero_count": neg_or_zero,
        "large_gap_count": large_gaps,
        "issues": issues,
    }
