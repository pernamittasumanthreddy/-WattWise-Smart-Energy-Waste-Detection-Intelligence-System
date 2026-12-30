from apps.tariffs.variance import decompose_bill_variance


def test_variance_decomposition_identity():
    res = decompose_bill_variance(1000.0, 0.15, 1200.0, 0.20)
    assert res["base_cost"] == 150.0
    assert res["actual_cost"] == 240.0
    assert res["volume_effect"] == 30.0
    assert res["rate_effect"] == 60.0
    assert res["volume_effect"] + res["rate_effect"] == res["total_variance"]
