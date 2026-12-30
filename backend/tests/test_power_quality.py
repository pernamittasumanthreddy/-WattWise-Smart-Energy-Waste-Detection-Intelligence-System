from apps.equipment.power_quality import analyze_power_factor


def test_power_triangle_exact_values():
    res = analyze_power_factor(80.0, 0.8, target_pf=0.90)
    assert res["apparent_kva"] == 100.0
    assert res["reactive_kvar"] == 60.0
    assert res["below_target"] is True
