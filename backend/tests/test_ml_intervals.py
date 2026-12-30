from ml_engine.consumption_prediction.intervals import conformal_intervals


def test_conformal_intervals():
    bands = conformal_intervals([10, 20, 30, 40], [11, 19, 32, 38], [2.0, 25.0], coverage=0.90)
    assert bands[0]["lower_kwh"] == 0.0
    assert bands[1]["lower_kwh"] < 25.0 < bands[1]["upper_kwh"]
