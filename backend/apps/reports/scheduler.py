"""Recurring report next-run schedule calculator."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone


def compute_next_report_run(frequency: str, from_dt: datetime | None = None) -> datetime:
    base = from_dt or datetime.now(timezone.utc)
    if base.tzinfo is None:
        base = base.replace(tzinfo=timezone.utc)
    freq = (frequency or "weekly").lower()
    if freq == "daily":
        return (base + timedelta(days=1)).replace(hour=6, minute=0, second=0, microsecond=0)
    if freq == "monthly":
        year = base.year + (1 if base.month == 12 else 0)
        month = 1 if base.month == 12 else base.month + 1
        return datetime(year, month, 1, 6, 0, 0, tzinfo=timezone.utc)
    return (base + timedelta(days=7)).replace(hour=6, minute=0, second=0, microsecond=0)
