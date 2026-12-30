"""Input and upload filename sanitization helpers."""
from __future__ import annotations

import os
import re

DEFAULT_ALLOWED = (".csv", ".xlsx", ".xls")


def sanitize_filename(name: str, max_len: int = 120) -> str:
    base = os.path.basename((name or "upload").replace("\\", "/"))
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base).strip("._")
    if not cleaned:
        cleaned = "upload"
    if len(cleaned) > max_len:
        stem, ext = os.path.splitext(cleaned)
        cleaned = stem[: max(1, max_len - len(ext))] + ext
    return cleaned


def is_safe_extension(filename: str, allowed: tuple[str, ...] = DEFAULT_ALLOWED) -> bool:
    ext = os.path.splitext(filename or "")[1].lower()
    return ext in {a.lower() for a in allowed}
