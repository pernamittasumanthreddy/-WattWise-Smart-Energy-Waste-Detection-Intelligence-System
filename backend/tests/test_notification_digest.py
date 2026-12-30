from apps.notifications.digest import build_notification_digest


def test_notification_digest():
    items = [
        {"is_read": False, "severity": "high", "category": "anomaly"},
        {"is_read": False, "severity": "high", "category": "maintenance"},
        {"is_read": True, "severity": "info", "category": "system"},
    ]
    d = build_notification_digest(items)
    assert d["unread_count"] == 2
    assert d["by_severity"]["high"] == 2
