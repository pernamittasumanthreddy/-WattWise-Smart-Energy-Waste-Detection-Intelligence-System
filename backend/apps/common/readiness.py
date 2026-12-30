"""Readiness diagnostic probe helpers for database and ML artifact storage."""
from __future__ import annotations

from pathlib import Path


def check_directory_ready(path: str | Path) -> dict:
    p = Path(path)
    try:
        p.mkdir(parents=True, exist_ok=True)
        return {"ok": p.exists() and p.is_dir(), "path": str(p)}
    except Exception as exc:
        return {"ok": False, "path": str(p), "error": str(exc)}


def aggregate_readiness(checks: dict[str, dict]) -> dict:
    all_ok = all(bool(v.get("ok")) for v in checks.values())
    return {"status": "ready" if all_ok else "degraded", "ok": all_ok, "checks": checks}
