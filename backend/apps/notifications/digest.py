"""Grouped notification digest builder."""
from __future__ import annotations

from collections import Counter


def build_notification_digest(items: list[dict]) -> dict:
    unread = [i for i in items if not i.get("is_read", False)]
    by_severity = dict(Counter(i.get("severity", "info") for i in unread))
    by_category = dict(Counter(i.get("category", "system") for i in unread))
    return {
        "total": len(items),
        "unread_count": len(unread),
        "by_severity": by_severity,
        "by_category": by_category,
    }
