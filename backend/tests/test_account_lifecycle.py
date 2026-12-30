from datetime import datetime, timedelta, timezone

from apps.accounts.lifecycle import can_deactivate_user, is_account_stale


def test_account_lifecycle_guards():
    now = datetime.now(timezone.utc)
    assert is_account_stale(None, 90, now) is True
    assert is_account_stale(now - timedelta(days=10), 90, now) is False
    assert is_account_stale(now - timedelta(days=120), 90, now) is True

    ok, msg = can_deactivate_user(1, 1, "org_admin", 2)
    assert ok is False and "own" in msg
    ok2, _ = can_deactivate_user(1, 2, "super_admin", 1)
    assert ok2 is False
    ok3, _ = can_deactivate_user(1, 2, "energy_analyst", 1)
    assert ok3 is True
