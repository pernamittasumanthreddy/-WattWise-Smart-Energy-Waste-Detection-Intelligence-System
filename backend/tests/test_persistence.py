from apps.anomalies.persistence import find_persistent_runs


def test_find_persistent_runs():
    vals = [10, 50, 52, 55, 10, 60, 61, 10]
    runs = find_persistent_runs(vals, threshold=40.0, min_length=3)
    assert runs == [{"start_idx": 1, "end_idx": 3, "length": 3}]
