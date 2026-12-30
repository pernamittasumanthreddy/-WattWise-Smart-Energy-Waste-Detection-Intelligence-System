from apps.energy.dedup import deduplicate_records


def test_deduplicate_records():
    recs = [
        {"building_id": 1, "timestamp": "2026-12-01T00:00:00Z", "kwh": 5.0},
        {"building_id": 1, "timestamp": "2026-12-01T00:00:00Z", "kwh": 5.0},
        {"building_id": 1, "timestamp": "2026-12-01T01:00:00Z", "kwh": 6.0},
    ]
    uniq, dups = deduplicate_records(recs)
    assert len(uniq) == 2
    assert dups == 1
