from ml_engine.consumption_prediction.blender import blend_predictions


def test_inverse_rmse_blender():
    res = blend_predictions([
        {"name": "lr", "rmse": 4.0, "preds": [10.0, 20.0]},
        {"name": "gbr", "rmse": 1.0, "preds": [15.0, 25.0]},
    ])
    assert round(sum(res["weights"].values()), 4) == 1.0
    assert res["weights"]["gbr"] == 0.8
    assert res["blended"] == [14.0, 24.0]
