from apps.buildings.carbon import estimate_emissions_co2e


def test_carbon_estimator_known_values():
    res = estimate_emissions_co2e(1000.0, factor_kg_per_kwh=0.42)
    assert res["emissions_kg_co2e"] == 420.0
    assert res["emissions_tons_co2e"] == 0.42
    india = estimate_emissions_co2e(1000.0, region="india_avg")
    assert india["emissions_kg_co2e"] == 710.0
