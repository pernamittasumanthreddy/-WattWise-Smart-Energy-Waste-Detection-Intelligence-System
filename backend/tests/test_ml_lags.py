from ml_engine.feature_engineering.lags import build_lag_matrix


def test_lag_matrix_zero_leakage():
    df = build_lag_matrix([10, 20, 30, 40, 50], lags=(1, 2))
    assert df.iloc[0]["target"] == 30.0
    assert df.iloc[0]["lag_1"] == 20.0
    assert df.iloc[0]["lag_2"] == 10.0
