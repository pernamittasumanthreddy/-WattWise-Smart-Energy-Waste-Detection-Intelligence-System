"""Smart meter telemetry freshness and dropout checker."""
from __future__ import annotations

from datetime import datetime, timezone


def check_meter_health(
    last_reading_at: datetime | None,
    warn_after_hours: float = 3.0,
    offline_after_hours: float = 12.0,
    now: datetime | None = None,
) -> dict:
    if last_reading_at is None:
        return {"status": "offline", "hours_since_reading": None}
    ref = now or datetime.now(timezone.utc)
    if last_reading_at.tzinfo is None:
        last_reading_at = last_reading_at.replace(tzinfo=timezone.utc)
    hours = max(0.0, (ref - last_reading_at).total_seconds() / 3600.0)
    if hours >= offline_after_hours:
        status = "offline"
    elif hours >= warn_after_hours:
        status = "delayed"
    else:
        status = "online"
    return {"status": status, "hours_since_reading": round(hours, 2)}
