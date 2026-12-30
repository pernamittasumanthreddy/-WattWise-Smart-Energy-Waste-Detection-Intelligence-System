"""Area-weighted energy target allocation across floors or zones."""
from __future__ import annotations


def allocate_target_by_area(building_target_kwh: float, items: list[dict]) -> list[dict]:
    if not items:
        return []
    total_area = sum(max(float(i.get("area_sqm", 0.0)), 0.0) for i in items)
    target = max(float(building_target_kwh or 0.0), 0.0)
    if total_area <= 0:
        equal = round(target / len(items), 2)
        return [{**i, "allocated_target_kwh": equal, "area_share_pct": round(100.0 / len(items), 2)} for i in items]

    out = []
    running = 0.0
    for idx, i in enumerate(items):
        area = max(float(i.get("area_sqm", 0.0)), 0.0)
        share = area / total_area
        if idx == len(items) - 1:
            alloc = round(target - running, 2)
        else:
            alloc = round(target * share, 2)
            running += alloc
        out.append({**i, "allocated_target_kwh": alloc, "area_share_pct": round(share * 100.0, 2)})
    return out
