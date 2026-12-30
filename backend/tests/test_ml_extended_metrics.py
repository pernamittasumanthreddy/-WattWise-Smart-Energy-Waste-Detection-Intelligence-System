from ml_engine.evaluation.extended_metrics import extended_regression_metrics


def test_extended_metrics():
    perfect = extended_regression_metrics([10, 20, 30], [10, 20, 30])
    assert perfect["medae"] == 0.0 and perfect["smape_pct"] == 0.0
    biased = extended_regression_metrics([10, 10, 10], [12, 12, 12])
    assert biased["mean_bias"] == 2.0
