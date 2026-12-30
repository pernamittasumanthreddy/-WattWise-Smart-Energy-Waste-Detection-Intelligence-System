"""Deterministic organization-scoped cache key generator."""
from __future__ import annotations

import hashlib
import json


def build_org_cache_key(org_id: int | str, scope: str, params: dict | None = None) -> str:
    normalized = json.dumps(params or {}, sort_keys=True, default=str)
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]
    return f"ww:org:{org_id}:{scope}:{digest}"
