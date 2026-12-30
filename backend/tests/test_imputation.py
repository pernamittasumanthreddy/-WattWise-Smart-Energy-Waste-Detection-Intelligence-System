from apps.energy.imputation import impute_missing_series


def test_linear_imputation():
    res = impute_missing_series([10.0, None, 20.0])
    assert res["imputed_count"] == 1
    assert res["values"] == [10.0, 15.0, 20.0]
