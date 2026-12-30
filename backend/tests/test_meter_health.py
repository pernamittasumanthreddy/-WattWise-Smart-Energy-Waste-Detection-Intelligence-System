from datetime import datetime, timedelta, timezone

from apps.equipment.meter_health import check_meter_health


def test_meter_health_states():
    now = datetime.now(timezone.utc)
    assert check_meter_health(now - timedelta(hours=1), now=now)["status"] == "online"
    assert check_meter_health(now - timedelta(hours=5), now=now)["status"] == "delayed"
    assert check_meter_health(now - timedelta(hours=20), now=now)["status"] == "offline"
    assert check_meter_health(None, now=now)["status"] == "offline"
