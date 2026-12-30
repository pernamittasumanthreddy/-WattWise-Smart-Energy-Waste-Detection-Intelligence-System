from apps.buildings.allocations import allocate_target_by_area


def test_area_weighted_allocation_sums_exactly():
    floors = [{"name": "F1", "area_sqm": 300}, {"name": "F2", "area_sqm": 700}]
    res = allocate_target_by_area(10000.0, floors)
    assert res[0]["allocated_target_kwh"] == 3000.0
    assert res[1]["allocated_target_kwh"] == 7000.0
    assert round(sum(r["allocated_target_kwh"] for r in res), 2) == 10000.0
