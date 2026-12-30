"""API pagination metadata calculation helper."""
from __future__ import annotations

import math


def build_pagination_meta(total_items: int, page: int = 1, page_size: int = 25) -> dict:
    total = max(0, int(total_items))
    size = max(1, int(page_size))
    total_pages = max(1, math.ceil(total / size))
    current = max(1, min(int(page), total_pages))
    return {
        "total_items": total,
        "page": current,
        "page_size": size,
        "total_pages": total_pages,
        "has_next": current < total_pages,
        "has_previous": current > 1,
    }
