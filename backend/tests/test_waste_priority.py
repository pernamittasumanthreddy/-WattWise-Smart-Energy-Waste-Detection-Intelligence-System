from apps.anomalies.priority import score_waste_finding


def test_waste_priority_scoring():
    p_low = score_waste_finding(50.0, 0.15, confirmed=False)
    p_conf = score_waste_finding(2000.0, 0.20, confirmed=True)
    assert p_conf["priority_score"] > p_low["priority_score"]
    assert p_conf["priority_level"] == "critical"
