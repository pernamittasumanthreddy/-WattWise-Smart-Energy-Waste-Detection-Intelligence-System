"""Anomaly-to-maintenance priority assignment matrix."""
from __future__ import annotations

SEVERITY_SCORE = {"low": 1, "medium": 2, "high": 3, "critical": 4}
CRITICALITY_SCORE = {"low": 1, "medium": 2, "high": 3}


def suggest_task_priority(anomaly_severity: str, asset_criticality: str = "medium") -> str:
    score = SEVERITY_SCORE.get((anomaly_severity or "").lower(), 2) + CRITICALITY_SCORE.get((asset_criticality or "").lower(), 2)
    if score >= 6:
        return "critical"
    if score >= 5:
        return "high"
    if score >= 3:
        return "medium"
    return "low"
