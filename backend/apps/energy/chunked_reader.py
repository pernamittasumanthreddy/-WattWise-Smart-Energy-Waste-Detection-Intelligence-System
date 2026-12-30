"""Memory-bounded CSV streaming reader for large energy datasets."""
from __future__ import annotations

import csv
import io
from collections.abc import Iterator


def iter_csv_chunks(csv_text: str, chunk_size: int = 500) -> Iterator[list[dict[str, str]]]:
    reader = csv.DictReader(io.StringIO(csv_text))
    batch: list[dict[str, str]] = []
    size = max(1, int(chunk_size))
    for row in reader:
        batch.append(row)
        if len(batch) >= size:
            yield batch
            batch = []
    if batch:
        yield batch
