from apps.recommendations.verification import verify_savings


def test_verify_savings():
    res = verify_savings(1000.0, 800.0, 0.20)
    assert res["verified_savings_kwh"] == 200.0
    assert res["reduction_pct"] == 20.0
    assert res["verified_cost_savings"] == 40.0
    assert res["improved"] is True
