from datetime import datetime, timezone

from apps.reports.naming import build_report_filename


def test_build_report_filename():
    ts = datetime(2026, 12, 30, 9, 15, 0, tzinfo=timezone.utc)
    name, mime = build_report_filename("Monthly Cost!", "xlsx", stamp=ts)
    assert name == "wattwise_monthly_cost_20261230_091500.xlsx"
    assert "spreadsheetml" in mime
