"""Organization resource quota evaluation utilities."""
from __future__ import annotations


def evaluate_quota(used: int, limit: int) -> dict:
    lim = max(int(limit), 0)
    u = max(int(used), 0)
    if lim == 0:
        return {"used": u, "limit": 0, "utilization_pct": 0.0, "status": "unlimited"}
    pct = (u / lim) * 100.0
    status = "exceeded" if u >= lim else "warning" if pct >= 80.0 else "ok"
    return {
        "used": u,
        "limit": lim,
        "remaining": max(0, lim - u),
        "utilization_pct": round(pct, 1),
        "status": status,
    }


def evaluate_org_quotas(buildings: int, users: int, readings: int, limits: dict) -> dict:
    results = {
        "buildings": evaluate_quota(buildings, limits.get("buildings", 50)),
        "users": evaluate_quota(users, limits.get("users", 200)),
        "readings": evaluate_quota(readings, limits.get("readings", 1_000_000)),
    }
    any_exceeded = any(v["status"] == "exceeded" for v in results.values())
    return {"any_exceeded": any_exceeded, "resources": results}
