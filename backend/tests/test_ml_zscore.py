from ml_engine.anomaly_detection.zscore_baseline import detect_rolling_zscore


def test_rolling_zscore_baseline():
    vals = [20.0, 20.5, 19.8, 20.1, 20.3, 19.9, 20.2, 20.0, 20.4, 19.7, 20.1, 20.2, 65.0]
    flagged = detect_rolling_zscore(vals, window=8, threshold=3.0)
    assert 12 in flagged
