"""HMAC-SHA256 signed organization invitation tokens."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time


def create_invite_token(
    email: str,
    organization_id: int,
    role: str,
    secret: str,
    ttl_seconds: int = 86400,
    now_ts: int | None = None,
) -> str:
    now = int(time.time()) if now_ts is None else int(now_ts)
    payload = {
        "email": email.strip().lower(),
        "org_id": int(organization_id),
        "role": role,
        "exp": now + int(ttl_seconds),
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    b64 = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    sig = hmac.new(secret.encode("utf-8"), b64.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"


def verify_invite_token(token: str, secret: str, now_ts: int | None = None) -> dict | None:
    if not token or "." not in token:
        return None
    b64, sig = token.split(".", 1)
    expected = hmac.new(secret.encode("utf-8"), b64.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    padded = b64 + "=" * (-len(b64) % 4)
    try:
        payload = json.loads(base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8"))
    except Exception:
        return None
    now = int(time.time()) if now_ts is None else int(now_ts)
    if int(payload.get("exp", 0)) <= now:
        return None
    return payload
