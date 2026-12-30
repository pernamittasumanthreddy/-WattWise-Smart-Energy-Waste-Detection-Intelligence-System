from apps.anomalies.weekend_waste import analyze_weekend_excess


def test_weekend_excess():
    res = analyze_weekend_excess([100.0, 100.0], [60.0, 60.0], expected_ratio=0.30)
    assert res["expected_weekend_kwh"] == 30.0
    assert res["excess_kwh_total"] == 60.0
    assert res["flagged"] is True
