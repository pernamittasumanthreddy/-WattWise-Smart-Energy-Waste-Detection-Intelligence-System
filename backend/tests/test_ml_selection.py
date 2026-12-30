import pandas as pd

from ml_engine.feature_engineering.selection import drop_low_variance_features


def test_drop_low_variance():
    df = pd.DataFrame({"const": [5.0, 5.0, 5.0], "signal": [1.0, 5.0, 9.0]})
    assert drop_low_variance_features(df, ["const", "signal"]) == ["signal"]
