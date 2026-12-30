from ml_engine.model_registry.retrain_policy import should_retrain_model


def test_retrain_policy():
    assert should_retrain_model("stable", 5, 5.0)["should_retrain"] is False
    assert should_retrain_model("significant_drift", 5, 5.0)["should_retrain"] is True
    assert should_retrain_model("stable", 45, 5.0)["should_retrain"] is True
    assert should_retrain_model("stable", 5, 30.0)["should_retrain"] is True
