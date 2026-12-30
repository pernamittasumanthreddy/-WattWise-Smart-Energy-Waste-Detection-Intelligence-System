from apps.maintenance.cost_summary import summarize_maintenance_costs


def test_maintenance_cost_summary():
    res = summarize_maintenance_costs([{"cost": 100.0}, {"cost": 200.0}, {"cost": 300.0}])
    assert res["total_cost"] == 600.0
    assert res["average_cost"] == 200.0
    assert res["max_cost"] == 300.0
