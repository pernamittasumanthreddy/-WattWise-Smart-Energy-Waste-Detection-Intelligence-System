from apps.anomalies.waste_analyzers import analyze_overnight_ratio


def test_overnight_ratio():
    ok = analyze_overnight_ratio([40.0, 42.0], [10.0, 11.0])
    assert ok["is_excessive"] is False
    bad = analyze_overnight_ratio([40.0, 40.0], [26.0, 28.0])
    assert bad["is_excessive"] is True
