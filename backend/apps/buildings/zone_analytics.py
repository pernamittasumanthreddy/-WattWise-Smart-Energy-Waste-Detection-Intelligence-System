"""Zone-level energy intensity ranking and hotspot identification."""
from __future__ import annotations

import numpy as np


def rank_zone_hotspots(zones: list[dict]) -> list[dict]:
    if not zones:
        return []
    enriched = []
    for z in zones:
        kwh = max(float(z.get("total_kwh", 0.0)), 0.0)
        area = max(float(z.get("area_sqm", 1.0)), 1.0)
        enriched.append({**z, "intensity_kwh_per_sqm": round(kwh / area, 3)})
    intensities = np.array([z["intensity_kwh_per_sqm"] for z in enriched], dtype=float)
    threshold = float(np.mean(intensities) + np.std(intensities))
    enriched.sort(key=lambda z: z["intensity_kwh_per_sqm"], reverse=True)
    for idx, z in enumerate(enriched, start=1):
        z["rank"] = idx
        z["is_hotspot"] = len(enriched) >= 2 and z["intensity_kwh_per_sqm"] > threshold
    return enriched
