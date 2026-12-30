"""Login history risk scoring helper for brute-force and IP churn detection."""
from __future__ import annotations


def assess_login_risk(events: list[dict]) -> dict:
    total = len(events)
    if total == 0:
        return {"risk_level": "low", "failed_count": 0, "distinct_ips": 0, "flags": []}

    failed = sum(1 for e in events if not e.get("success", True))
    ips = {e.get("ip_address") for e in events if e.get("ip_address")}
    flags: list[str] = []

    if failed >= 5:
        flags.append(f"High failure volume: {failed} failed login attempts.")
    elif failed >= 3:
        flags.append(f"Repeated failures: {failed} failed attempts observed.")

    if len(ips) >= 4:
        flags.append(f"Access observed from {len(ips)} distinct IP addresses.")

    if failed >= 5 or len(ips) >= 5:
        level = "high"
    elif failed >= 3 or len(ips) >= 3:
        level = "elevated"
    else:
        level = "low"

    return {
        "risk_level": level,
        "total_events": total,
        "failed_count": failed,
        "failure_rate_pct": round((failed / total) * 100.0, 1),
        "distinct_ips": len(ips),
        "flags": flags,
    }
