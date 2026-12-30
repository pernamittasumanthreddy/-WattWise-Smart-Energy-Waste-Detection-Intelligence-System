from ml_engine.anomaly_detection.calibration import calibrate_f1_threshold


def test_f1_threshold_calibrator():
    scores = [0.1, 0.2, 0.3, 0.8, 0.9, 0.95]
    labels = [0, 0, 0, 1, 1, 1]
    res = calibrate_f1_threshold(scores, labels)
    assert res["best_f1"] == 1.0
    assert 0.3 <= res["best_threshold"] <= 0.8
