from ml_engine.evaluation.cv_splits import expanding_window_splits


def test_expanding_window_no_leakage():
    splits = expanding_window_splits(50, n_splits=3, min_train=20)
    assert len(splits) == 3
    for tr, te in splits:
        assert max(tr) < min(te)
