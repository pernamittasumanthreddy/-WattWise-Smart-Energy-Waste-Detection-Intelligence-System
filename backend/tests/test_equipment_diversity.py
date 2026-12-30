from apps.equipment.diversity import compute_diversity_factor


def test_diversity_factor():
    res = compute_diversity_factor([30.0, 20.0, 50.0], 80.0)
    assert res["sum_individual_peaks_kw"] == 100.0
    assert res["diversity_factor"] == 1.25
    assert res["coincidence_factor"] == 0.8
