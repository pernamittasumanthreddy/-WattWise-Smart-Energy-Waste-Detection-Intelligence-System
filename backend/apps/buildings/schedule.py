"""Building operating schedule evaluation helpers."""
from __future__ import annotations

from datetime import date, datetime


def is_within_operating_schedule(
    ts: datetime,
    start_hour: int = 8,
    end_hour: int = 19,
    operates_weekends: bool = False,
    holidays: set[date] | None = None,
) -> bool:
    if holidays and ts.date() in holidays:
        return False
    if not operates_weekends and ts.weekday() >= 5:
        return False
    hour = ts.hour
    if start_hour < end_hour:
        return start_hour <= hour < end_hour
    if start_hour > end_hour:
        return hour >= start_hour or hour < end_hour
    return True
