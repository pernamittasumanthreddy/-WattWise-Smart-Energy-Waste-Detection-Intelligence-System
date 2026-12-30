from apps.organizations.quotas import evaluate_org_quotas


def test_org_quotas():
    res = evaluate_org_quotas(42, 10, 500000, {"buildings": 50, "users": 200, "readings": 500000})
    assert res["any_exceeded"] is True
    assert res["resources"]["buildings"]["status"] == "warning"
    assert res["resources"]["users"]["status"] == "ok"
    assert res["resources"]["readings"]["status"] == "exceeded"
