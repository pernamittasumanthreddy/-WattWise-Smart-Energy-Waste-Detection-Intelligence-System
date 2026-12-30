from apps.energy.load_metrics import compute_load_factor


def test_load_factor_known_values():
    res = compute_load_factor([25.0, 25.0, 50.0, 100.0])
    assert res["avg_kwh"] == 50.0
    assert res["peak_kwh"] == 100.0
    assert res["load_factor"] == 0.5
    assert res["peak_to_avg_ratio"] == 2.0
