from apps.buildings.room_metrics import normalize_room_consumption


def test_room_normalization():
    m = normalize_room_consumption(250.0, 50.0, 10)
    assert m["kwh_per_sqm"] == 5.0
    assert m["kwh_per_occupant"] == 25.0
    empty = normalize_room_consumption(100.0, 0.0, 0)
    assert empty["kwh_per_sqm"] is None
    assert empty["kwh_per_occupant"] is None
