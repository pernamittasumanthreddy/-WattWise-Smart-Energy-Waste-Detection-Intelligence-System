"""Deterministic energy reading deduplication utilities."""
from __future__ import annotations

import hashlib


def reading_fingerprint(building_id: int, timestamp_iso: str, zone_id=None, equipment_id=None) -> str:
    raw = f"{building_id}|{zone_id or ''}|{equipment_id or ''}|{timestamp_iso.strip()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def deduplicate_records(records: list[dict]) -> tuple[list[dict], int]:
    seen = set()
    unique = []
    dups = 0
    for r in records:
        fp = reading_fingerprint(r["building_id"], r["timestamp"], r.get("zone_id"), r.get("equipment_id"))
        if fp in seen:
            dups += 1
        else:
            seen.add(fp)
            unique.append(r)
    return unique, dups
