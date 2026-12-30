"""Dataset import summary digest builder."""
from __future__ import annotations


def build_import_digest(total: int, imported: int, duplicates: int, failed: int) -> dict:
    denom = max(int(total), 1)
    return {
        "total_rows": int(total),
        "imported_rows": int(imported),
        "duplicate_rows": int(duplicates),
        "failed_rows": int(failed),
        "acceptance_rate_pct": round((imported / denom) * 100.0, 1),
        "duplicate_rate_pct": round((duplicates / denom) * 100.0, 1),
        "error_rate_pct": round((failed / denom) * 100.0, 1),
    }
