from apps.energy.outliers import flag_outliers_iqr_mad


def test_iqr_mad_spike_detection():
    vals = [10.0, 10.5, 11.0, 10.2, 10.8, 10.4, 10.1, 95.0]
    res = flag_outliers_iqr_mad(vals)
    assert 7 in res["outlier_indices"]
    assert 0 not in res["outlier_indices"]
