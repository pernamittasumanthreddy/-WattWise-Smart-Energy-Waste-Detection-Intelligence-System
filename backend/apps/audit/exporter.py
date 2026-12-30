"""Audit log CSV and JSON export formatter with formula-injection protection."""
from __future__ import annotations

import csv
import io
import json


def sanitize_cell(value) -> str:
    s = "" if value is None else str(value)
    if s and s[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + s
    return s


def audit_rows_to_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    headers = ["created_at", "action", "user_email", "entity_type", "entity_id", "ip_address"]
    writer = csv.writer(buf)
    writer.writerow(headers)
    for r in rows:
        writer.writerow([sanitize_cell(r.get(h, "")) for h in headers])
    return buf.getvalue()


def audit_rows_to_json(rows: list[dict]) -> str:
    return json.dumps(rows, indent=2, default=str)
