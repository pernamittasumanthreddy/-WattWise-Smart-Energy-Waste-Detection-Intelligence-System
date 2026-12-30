from datetime import datetime, timedelta, timezone

from apps.energy.resampling import resample_readings


def test_resample_hourly_to_daily():
    start = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
    recs = [{"timestamp": (start + timedelta(hours=i)).isoformat(), "kwh": 2.0} for i in range(24)]
    daily = resample_readings(recs, "day")
    assert len(daily) == 1
    assert daily[0]["total_kwh"] == 48.0
    assert daily[0]["count"] == 24
