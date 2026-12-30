"""Recommendation impact vs implementation difficulty matrix."""
from __future__ import annotations


def classify_recommendation_quadrant(estimated_kwh_savings: float, difficulty: str, threshold_kwh: float = 250.0) -> str:
    high_impact = float(estimated_kwh_savings or 0.0) >= threshold_kwh
    low_effort = (difficulty or "").lower() == "easy"
    if high_impact and low_effort:
        return "quick_win"
    if high_impact and not low_effort:
        return "major_project"
    if not high_impact and low_effort:
        return "fill_in"
    return "low_priority"
