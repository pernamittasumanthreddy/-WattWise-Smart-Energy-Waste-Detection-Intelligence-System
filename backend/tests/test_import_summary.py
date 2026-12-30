from apps.energy.import_summary import build_import_digest


def test_import_digest():
    d = build_import_digest(100, 80, 15, 5)
    assert d["acceptance_rate_pct"] == 80.0
    assert d["duplicate_rate_pct"] == 15.0
    assert d["error_rate_pct"] == 5.0
