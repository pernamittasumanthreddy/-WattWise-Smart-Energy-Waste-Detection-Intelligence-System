"""Structured JSON logging and sensitive-field redaction helpers."""
from __future__ import annotations

import json

SENSITIVE_KEYS = {"password", "token", "access", "refresh", "secret", "authorization", "api_key"}


def redact_sensitive(obj):
    if isinstance(obj, dict):
        return {
            k: "[REDACTED]" if k.lower() in SENSITIVE_KEYS else redact_sensitive(v)
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [redact_sensitive(i) for i in obj]
    return obj


def format_json_event(event: str, level: str = "INFO", payload: dict | None = None) -> str:
    record = {"level": level.upper(), "event": event, "data": redact_sensitive(payload or {})}
    return json.dumps(record, default=str)
