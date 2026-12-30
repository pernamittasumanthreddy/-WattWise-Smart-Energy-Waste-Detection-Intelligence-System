"""Maintenance task SLA and overdue classifier."""
from __future__ import annotations

from datetime import date


def classify_task_sla(status: str, due_date: date | None, as_of: date | None = None, warn_days: int = 2) -> str:
    if (status or "").lower() in ("completed", "cancelled"):
        return "completed"
    if due_date is None:
        return "unscheduled"
    ref = as_of or date.today()
    remaining = (due_date - ref).days
    if remaining < 0:
        return "overdue"
    if remaining <= warn_days:
        return "due_soon"
    return "on_track"
