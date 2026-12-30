from apps.energy.timestamps import parse_to_utc


def test_parse_to_utc():
    dt1 = parse_to_utc("2026-12-01T12:00:00+02:00")
    assert dt1 is not None and dt1.hour == 10
    dt2 = parse_to_utc("01/12/2026 08:30")
    assert dt2 is not None and dt2.year == 2026 and dt2.hour == 8
    assert parse_to_utc("not-a-timestamp") is None
