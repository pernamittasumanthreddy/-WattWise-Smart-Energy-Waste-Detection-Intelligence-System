from apps.buildings.zone_analytics import rank_zone_hotspots


def test_zone_hotspot_ranking():
    zones = [
        {"name": "Lobby", "area_sqm": 200, "total_kwh": 400},
        {"name": "Server Closet", "area_sqm": 20, "total_kwh": 800},
        {"name": "Office", "area_sqm": 500, "total_kwh": 1000},
    ]
    ranked = rank_zone_hotspots(zones)
    assert ranked[0]["name"] == "Server Closet"
    assert ranked[0]["intensity_kwh_per_sqm"] == 40.0
    assert ranked[0]["is_hotspot"] is True
