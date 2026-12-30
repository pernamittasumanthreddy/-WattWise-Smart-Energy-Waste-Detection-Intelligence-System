"""Maintenance cost rollup helper."""
from __future__ import annotations


def summarize_maintenance_costs(records: list[dict]) -> dict:
    if not records:
        return {"record_count": 0, "total_cost": 0.0, "average_cost": 0.0, "max_cost": 0.0}
    costs = [max(0.0, float(r.get("cost", 0.0))) for r in records]
    total = sum(costs)
    return {
        "record_count": len(costs),
        "total_cost": round(total, 2),
        "average_cost": round(total / len(costs), 2),
        "max_cost": round(max(costs), 2),
    }
