from apps.equipment.roi import estimate_retrofit_roi


def test_retrofit_roi_known_values():
    res = estimate_retrofit_roi(3000.0, 10000.0, 0.15, horizon_years=5)
    assert res["annual_cost_savings"] == 1500.0
    assert res["simple_payback_years"] == 2.0
    assert res["net_savings"] == 4500.0
    assert res["roi_pct"] == 150.0
