from ml_engine.evaluation.importance import rank_feature_importances


def test_rank_feature_importances():
    ranked = rank_feature_importances(["a", "b", "c"], [1.0, 3.0, 6.0])
    assert ranked[0]["feature"] == "c"
    assert ranked[0]["importance"] == 0.6
    assert round(sum(r["importance"] for r in ranked), 4) == 1.0
