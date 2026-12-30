from apps.buildings.degree_days import calculate_degree_days


def test_degree_days_known_values():
    res = calculate_degree_days([10.0, 18.0, 26.0], base_temp_c=18.0)
    assert res["hdd"] == 8.0
    assert res["cdd"] == 8.0
    assert res["days"] == 3
