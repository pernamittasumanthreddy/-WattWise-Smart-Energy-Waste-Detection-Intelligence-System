from apps.accounts.risk import assess_login_risk


def test_login_risk_levels():
    normal = [{"success": True, "ip_address": "10.0.0.1"}] * 3
    assert assess_login_risk(normal)["risk_level"] == "low"

    attack = [{"success": False, "ip_address": f"192.0.2.{i}"} for i in range(6)]
    res = assess_login_risk(attack)
    assert res["risk_level"] == "high"
    assert res["failed_count"] == 6
    assert res["distinct_ips"] == 6
