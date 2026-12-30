from ml_engine.pipelines.seasonal_presets import get_seasonal_multiplier


def test_seasonal_multipliers():
    assert get_seasonal_multiplier(7, "hvac") > get_seasonal_multiplier(4, "hvac")
    assert get_seasonal_multiplier(1, "lighting") > get_seasonal_multiplier(7, "lighting")
