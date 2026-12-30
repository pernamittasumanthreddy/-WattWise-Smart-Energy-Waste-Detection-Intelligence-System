"""Safe JWT metadata inspection helpers (no secret signature verification)."""
from __future__ import annotations

import base64
import json
import time


def inspect_jwt_metadata(token: str, now_ts: int | None = None) -> dict:
    parts = (token or "").split(".")
    if len(parts) != 3:
        return {"valid_structure": False, "expired": True, "remaining_seconds": 0}
    payload_b64 = parts[1] + "=" * (-len(parts[1]) % 4)
    try:
        payload = json.loads(base64.urlsafe_b64decode(payload_b64.encode("ascii")).decode("utf-8"))
    except Exception:
        return {"valid_structure": False, "expired": True, "remaining_seconds": 0}
    now = int(time.time()) if now_ts is None else int(now_ts)
    exp = int(payload.get("exp", 0) or 0)
    remaining = max(0, exp - now)
    return {
        "valid_structure": True,
        "token_type": payload.get("token_type", ""),
        "role": payload.get("role", ""),
        "organization_id": payload.get("organization_id"),
        "exp": exp,
        "remaining_seconds": remaining,
        "expired": exp <= now,
    }
