"""Expanding-window chronological cross-validation index generator."""
from __future__ import annotations


def expanding_window_splits(n_samples: int, n_splits: int = 3, min_train: int = 12) -> list[tuple[list[int], list[int]]]:
    if n_samples <= min_train + n_splits:
        return []
    val_size = max(1, (n_samples - min_train) // n_splits)
    splits = []
    for k in range(n_splits):
        train_end = min_train + k * val_size
        val_end = n_samples if k == n_splits - 1 else min(n_samples, train_end + val_size)
        if val_end > train_end:
            splits.append((list(range(0, train_end)), list(range(train_end, val_end))))
    return splits
