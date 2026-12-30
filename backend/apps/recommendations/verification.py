"""Before-and-after Measurement & Verification (M&V) savings helper."""
from __future__ import annotations


def verify_savings(baseline_kwh: float, post_kwh: float, tariff_rate: float) -> dict:
    base = max(0.0, float(baseline_kwh or 0.0))
    post = max(0.0, float(post_kwh or 0.0))
    saved_kwh = base - post
    pct = (saved_kwh / base * 100.0) if base > 0 else 0.0
    saved_cost = saved_kwh * max(0.0, float(tariff_rate or 0.0))
    return {
        "baseline_kwh": round(base, 2),
        "post_kwh": round(post, 2),
        "verified_savings_kwh": round(saved_kwh, 2),
        "reduction_pct": round(pct, 2),
        "verified_cost_savings": round(saved_cost, 2),
        "improved": saved_kwh > 0,
    }
