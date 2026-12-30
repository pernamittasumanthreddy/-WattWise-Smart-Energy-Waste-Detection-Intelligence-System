"""Notification throttling and deduplication cooldown policy."""
from __future__ import annotations

from datetime import datetime, timezone


def should_send_notification(
    last_sent_at: datetime | None,
    cooldown_minutes: int = 60,
    now: datetime | None = None,
) -> bool:
    if last_sent_at is None:
        return True
    ref = now or datetime.now(timezone.utc)
    if last_sent_at.tzinfo is None:
        last_sent_at = last_sent_at.replace(tzinfo=timezone.utc)
    elapsed_min = (ref - last_sent_at).total_seconds() / 60.0
    return elapsed_min >= max(0, cooldown_minutes)
