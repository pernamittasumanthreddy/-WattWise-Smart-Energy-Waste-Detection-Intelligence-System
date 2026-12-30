from datetime import date

from apps.maintenance.sla import classify_task_sla


def test_task_sla_classification():
    today = date(2026, 12, 30)
    assert classify_task_sla("pending", date(2026, 12, 28), today) == "overdue"
    assert classify_task_sla("in_progress", date(2026, 12, 31), today) == "due_soon"
    assert classify_task_sla("pending", date(2027, 1, 15), today) == "on_track"
    assert classify_task_sla("completed", date(2026, 12, 1), today) == "completed"
