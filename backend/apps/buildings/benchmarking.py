"""Building Energy Use Intensity (EUI) benchmarking & peer ranking service."""
from __future__ import annotations

from django.db.models import Sum
from django.db.models.functions import Coalesce

from apps.energy.models import EnergyReading

# Illustrative reference EUI ranges (kWh/sqm per 30-day period) for relative context only.
REFERENCE_MONTHLY_EUI = {
    "office": 15.0,
    "commercial": 19.0,
    "educational": 12.0,
    "hospital": 32.0,
    "industrial": 38.0,
    "residential": 9.0,
}


def compute_building_benchmarks(buildings) -> dict:
    rows = []
    for b in buildings:
        readings = EnergyReading.objects.filter(building=b)
        total_kwh = float(readings.aggregate(t=Coalesce(Sum("kwh"), 0.0))["t"])
        area = max(float(b.area_sqm or 1.0), 1.0)
        eui = total_kwh / area
        ref_eui = REFERENCE_MONTHLY_EUI.get(b.building_type, 16.0)
        target_kwh = float(b.monthly_target_kwh or 0.0)
        target_eui = target_kwh / area if target_kwh > 0 else ref_eui
        variance_vs_ref_pct = ((eui - ref_eui) / ref_eui) * 100.0 if ref_eui > 0 else 0.0

        if eui <= ref_eui * 0.85:
            rating = "excellent"
        elif eui <= ref_eui:
            rating = "good"
        elif eui <= ref_eui * 1.2:
            rating = "fair"
        else:
            rating = "needs_attention"

        rows.append(
            {
                "building_id": b.id,
                "building_name": b.name,
                "building_type": b.building_type,
                "area_sqm": round(area, 2),
                "total_kwh": round(total_kwh, 2),
                "eui_kwh_per_sqm": round(eui, 3),
                "reference_eui_kwh_per_sqm": ref_eui,
                "target_eui_kwh_per_sqm": round(target_eui, 3),
                "variance_vs_reference_pct": round(variance_vs_ref_pct, 1),
                "rating": rating,
            }
        )

    # Sort best (lowest EUI) to highest and compute rank + percentile
    rows.sort(key=lambda r: r["eui_kwh_per_sqm"])
    count = len(rows)
    for idx, row in enumerate(rows, start=1):
        row["rank"] = idx
        row["efficiency_percentile"] = (
            round(((count - idx) / (count - 1)) * 100.0, 1) if count > 1 else 100.0
        )

    avg_eui = round(sum(r["eui_kwh_per_sqm"] for r in rows) / count, 3) if count else 0.0
    return {
        "building_count": count,
        "average_eui_kwh_per_sqm": avg_eui,
        "reference_note": "Reference EUI values are indicative monthly baselines for comparison only.",
        "benchmarks": rows,
    }
