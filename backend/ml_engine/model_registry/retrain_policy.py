"""Retraining trigger policy evaluator."""
from __future__ import annotations


def should_retrain_model(
    drift_status: str,
    model_age_days: int,
    false_positive_rate_pct: float = 0.0,
    max_age_days: int = 30,
) -> dict:
    reasons = []
    if drift_status == "significant_drift":
        reasons.append("Significant data distribution drift detected.")
    if model_age_days >= max_age_days:
        reasons.append(f"Model age ({model_age_days} days) reached max policy ({max_age_days} days).")
    if false_positive_rate_pct >= 25.0:
        reasons.append(f"False-positive feedback rate ({false_positive_rate_pct:.1f}%) exceeds 25% threshold.")
    return {"should_retrain": len(reasons) > 0, "reasons": reasons}
