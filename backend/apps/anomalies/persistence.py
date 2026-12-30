"""Persistent high-consumption contiguous run detector."""
from __future__ import annotations


def find_persistent_runs(values: list[float], threshold: float, min_length: int = 3) -> list[dict]:
    runs = []
    start = None
    for idx, v in enumerate(values):
        if float(v) > threshold:
            if start is None:
                start = idx
        else:
            if start is not None and (idx - start) >= min_length:
                runs.append({"start_idx": start, "end_idx": idx - 1, "length": idx - start})
            start = None
    if start is not None and (len(values) - start) >= min_length:
        runs.append({"start_idx": start, "end_idx": len(values) - 1, "length": len(values) - start})
    return runs
