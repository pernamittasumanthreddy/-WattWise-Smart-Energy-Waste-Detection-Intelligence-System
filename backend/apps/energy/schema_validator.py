"""CSV/Excel header schema pre-validation helper."""
from __future__ import annotations

from apps.energy.importers import COLUMN_ALIASES


def validate_import_headers(columns: list[str]) -> dict:
    normalized_input = [str(c).strip().lower().replace(" ", "_") for c in columns]
    mapped: dict[str, str] = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in normalized_input:
                mapped[canonical] = alias
                break
    missing = [req for req in ("timestamp", "kwh") if req not in mapped]
    return {
        "valid": len(missing) == 0,
        "mapped_columns": mapped,
        "missing_required": missing,
        "unknown_columns": [c for c in normalized_input if c not in mapped.values()],
    }
