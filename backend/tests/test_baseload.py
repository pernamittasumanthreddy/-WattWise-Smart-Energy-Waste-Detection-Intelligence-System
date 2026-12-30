from apps.energy.baseload import separate_baseload


def test_baseload_sums_to_total():
    vals = [10.0] * 5 + [50.0] * 5
    res = separate_baseload(vals, percentile=10.0)
    assert res["baseload_per_interval"] == 10.0
    assert res["baseload_total_kwh"] == 100.0
    assert res["variable_kwh"] == 200.0
