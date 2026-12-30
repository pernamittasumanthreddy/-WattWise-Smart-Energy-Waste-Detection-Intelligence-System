from datetime import date

from apps.equipment.health import assess_maintenance_risk


def test_maintenance_risk_scoring():
    today = date(2026, 12, 30)
    assert assess_maintenance_risk(date(2026, 11, 1), 180, today)["risk"] == "low"
    assert assess_maintenance_risk(date(2026, 5, 1), 180, today)["overdue"] is True
    assert assess_maintenance_risk(None, 180, today)["risk"] == "high"
