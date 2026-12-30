"""Generate verifiable SHA-256 checksum manifests for backup files."""
from __future__ import annotations

import hashlib
from pathlib import Path


def file_checksum_entry(path: str | Path) -> dict:
    p = Path(path)
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return {"file": p.name, "size_bytes": p.stat().st_size, "sha256": h.hexdigest()}
