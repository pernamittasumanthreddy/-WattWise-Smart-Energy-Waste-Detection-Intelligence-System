from datetime import datetime, timedelta, timezone

from apps.notifications.policy import should_send_notification


def test_notification_cooldown():
    now = datetime.now(timezone.utc)
    assert should_send_notification(None, 60, now) is True
    assert should_send_notification(now - timedelta(minutes=15), 60, now) is False
    assert should_send_notification(now - timedelta(minutes=90), 60, now) is True
