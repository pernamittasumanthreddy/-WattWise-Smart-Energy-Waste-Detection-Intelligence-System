from datetime import date, datetime, timezone

from apps.buildings.schedule import is_within_operating_schedule


def test_operating_schedule():
    mon_noon = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
    mon_night = datetime(2026, 12, 7, 23, 0, tzinfo=timezone.utc)
    sat_noon = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)
    assert is_within_operating_schedule(mon_noon, 8, 19, False) is True
    assert is_within_operating_schedule(mon_night, 8, 19, False) is False
    assert is_within_operating_schedule(sat_noon, 8, 19, False) is False
    assert is_within_operating_schedule(sat_noon, 8, 19, True) is True
    assert is_within_operating_schedule(mon_noon, 8, 19, False, {date(2026, 12, 7)}) is False
