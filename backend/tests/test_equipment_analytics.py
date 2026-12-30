from apps.equipment.analytics import compute_duty_cycle


def test_duty_cycle_known_values():
    res = compute_duty_cycle(120.0, 10.0, 24.0)
    assert res["max_possible_kwh"] == 240.0
    assert res["utilization_pct"] == 50.0
    assert res["status"] == "normal"
    over = compute_duty_cycle(260.0, 10.0, 24.0)
    assert over["status"] == "overloaded"
