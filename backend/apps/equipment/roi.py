"""Equipment retrofit simple payback and ROI calculator."""
from __future__ import annotations


def estimate_retrofit_roi(
    upgrade_cost: float,
    annual_kwh_savings: float,
    tariff_rate: float,
    horizon_years: int = 5,
) -> dict:
    cost = max(float(upgrade_cost or 0.0), 0.0)
    kwh = max(float(annual_kwh_savings or 0.0), 0.0)
    rate = max(float(tariff_rate or 0.0), 0.0)
    annual_savings = kwh * rate
    payback = (cost / annual_savings) if annual_savings > 0 else None
    net_savings = (annual_savings * horizon_years) - cost
    roi_pct = ((net_savings / cost) * 100.0) if cost > 0 else 0.0
    return {
        "upgrade_cost": round(cost, 2),
        "annual_kwh_savings": round(kwh, 2),
        "annual_cost_savings": round(annual_savings, 2),
        "simple_payback_years": round(payback, 2) if payback is not None else None,
        "horizon_years": horizon_years,
        "net_savings": round(net_savings, 2),
        "roi_pct": round(roi_pct, 1),
    }
