from apps.tariffs.demand import calculate_demand_charge


def test_demand_charge():
    res = calculate_demand_charge([40.0, 120.0, 95.0], 12.50)
    assert res["peak_kw"] == 120.0
    assert res["demand_charge"] == 1500.0
