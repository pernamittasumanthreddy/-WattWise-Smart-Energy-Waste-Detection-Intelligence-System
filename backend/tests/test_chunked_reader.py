from apps.energy.chunked_reader import iter_csv_chunks


def test_iter_csv_chunks():
    lines = ["timestamp,kwh"] + [f"2026-12-01T00:{i:02d}:00Z,{i}" for i in range(5)]
    chunks = list(iter_csv_chunks("\n".join(lines), chunk_size=2))
    assert [len(c) for c in chunks] == [2, 2, 1]
