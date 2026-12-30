from datetime import datetime, timezone

from apps.reports.scheduler import compute_next_report_run


def test_report_schedule_planner():
    now = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    assert compute_next_report_run("daily", now).day == 16
    assert compute_next_report_run("weekly", now).day == 22
    m = compute_next_report_run("monthly", now)
    assert (m.year, m.month, m.day) == (2027, 1, 1)
