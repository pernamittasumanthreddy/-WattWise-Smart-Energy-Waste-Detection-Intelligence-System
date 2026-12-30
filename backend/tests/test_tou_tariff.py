from apps.tariffs.tou import calculate_tou_cost


def test_tou_cost_exact():
    readings = [{"hour": 2, "kwh": 10}, {"hour": 12, "kwh": 20}]
    res = calculate_tou_cost(readings, peak_rate=0.25, off_peak_rate=0.10, peak_start_hour=9, peak_end_hour=20)
    assert res["peak_cost"] == 5.0
    assert res["off_peak_cost"] == 1.0
    assert res["total_cost"] == 6.0
