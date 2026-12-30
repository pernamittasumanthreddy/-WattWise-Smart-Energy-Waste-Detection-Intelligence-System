"""Equipment maintenance-age wear-risk scorer."""
from __future__ import annotations

from datetime import date


def assess_maintenance_risk(
    last_service_date: date | None,
    recommended_interval_days: int = 180,
    as_of: date | None = None,
) -> dict:
    ref = as_of or date.today()
    if last_service_date is None:
        return {"days_since_service": None, "risk": "high", "overdue": True}
    days = max(0, (ref - last_service_date).days)
    overdue = days > recommended_interval_days
    ratio = days / max(recommended_interval_days, 1)
    risk = "high" if ratio >= 1.15 else "medium" if ratio >= 0.85 else "low"
    return {
        "days_since_service": days,
        "recommended_interval_days": recommended_interval_days,
        "overdue": overdue,
        "risk": risk,
    }
