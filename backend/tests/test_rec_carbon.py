from apps.recommendations.carbon_impact import estimate_recommendation_carbon_savings


def test_rec_carbon_savings():
    res = estimate_recommendation_carbon_savings(2000.0, region="global_avg")
    assert res["emissions_kg_co2e"] == 840.0
    assert res["emissions_tons_co2e"] == 0.84
