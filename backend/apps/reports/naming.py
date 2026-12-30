"""Safe report filename and MIME type builder."""
from __future__ import annotations

import re
from datetime import datetime, timezone

MIME_TYPES = {
    "pdf": "application/pdf",
    "csv": "text/csv",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


def build_report_filename(report_type: str, file_format: str, stamp: datetime | None = None) -> tuple[str, str]:
    safe_type = re.sub(r"[^a-z0-9_]+", "_", (report_type or "energy").lower()).strip("_") or "energy"
    ext = (file_format or "pdf").lower().lstrip(".")
    if ext not in MIME_TYPES:
        ext = "pdf"
    ts = (stamp or datetime.now(timezone.utc)).strftime("%Y%m%d_%H%M%S")
    return f"wattwise_{safe_type}_{ts}.{ext}", MIME_TYPES[ext]
