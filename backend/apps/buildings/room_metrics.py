"""Room energy normalization metrics."""
from __future__ import annotations


def normalize_room_consumption(total_kwh: float, area_sqm: float, occupancy: int) -> dict:
    kwh = max(float(total_kwh or 0.0), 0.0)
    area = max(float(area_sqm or 0.0), 0.0)
    occ = max(int(occupancy or 0), 0)
    return {
        "total_kwh": round(kwh, 2),
        "kwh_per_sqm": round(kwh / area, 3) if area > 0 else None,
        "kwh_per_occupant": round(kwh / occ, 3) if occ > 0 else None,
    }
