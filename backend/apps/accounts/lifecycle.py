"""Account lifecycle safety guards and staleness detection."""
from __future__ import annotations

from datetime import datetime, timezone


def is_account_stale(last_login: datetime | None, threshold_days: int = 90, now: datetime | None = None) -> bool:
    if last_login is None:
        return True
    ref = now or datetime.now(timezone.utc)
    if last_login.tzinfo is None:
        last_login = last_login.replace(tzinfo=timezone.utc)
    return (ref - last_login).days >= threshold_days


def can_deactivate_user(
    actor_id: int,
    target_id: int,
    target_role: str,
    active_super_admins: int,
) -> tuple[bool, str]:
    if actor_id == target_id:
        return False, "You cannot deactivate your own account."
    if target_role == "super_admin" and active_super_admins <= 1:
        return False, "Cannot deactivate the last remaining active Super Administrator."
    return True, "Allowed"
