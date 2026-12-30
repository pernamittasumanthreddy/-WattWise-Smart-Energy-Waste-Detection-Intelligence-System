from apps.maintenance.prioritizer import suggest_task_priority


def test_maintenance_priority_matrix():
    assert suggest_task_priority("critical", "high") == "critical"
    assert suggest_task_priority("low", "low") == "low"
    assert suggest_task_priority("high", "medium") == "high"
