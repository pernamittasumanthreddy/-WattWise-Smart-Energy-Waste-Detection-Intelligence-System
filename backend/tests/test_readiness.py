from apps.common.readiness import aggregate_readiness, check_directory_ready


def test_readiness_aggregation(tmp_path):
    d = check_directory_ready(tmp_path / "artifacts")
    assert d["ok"] is True
    assert aggregate_readiness({"storage": d})["status"] == "ready"
    assert aggregate_readiness({"db": {"ok": False}, "storage": d})["status"] == "degraded"
