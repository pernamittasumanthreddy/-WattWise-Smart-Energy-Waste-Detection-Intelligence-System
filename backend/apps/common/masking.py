"""Secret masking and non-reversible SHA-256 fingerprint utilities."""
from __future__ import annotations

import hashlib


def mask_secret(value: str, visible_tail: int = 4) -> str:
    s = value or ""
    if len(s) <= visible_tail:
        return "*" * len(s)
    return "*" * min(12, len(s) - visible_tail) + s[-visible_tail:]


def short_fingerprint(value: str, length: int = 12) -> str:
    digest = hashlib.sha256((value or "").encode("utf-8")).hexdigest()
    return digest[: max(6, min(64, length))]
