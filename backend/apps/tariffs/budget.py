"""Monthly electricity budget burn-rate and projection helper."""
from __future__ import annotations


def project_monthly_budget(spend_to_date: float, monthly_budget: float, day_of_month: int, days_in_month: int = 30) -> dict:
    spent = max(0.0, float(spend_to_date or 0.0))
    budget = max(0.0, float(monthly_budget or 0.0))
    elapsed = max(1, min(int(day_of_month), int(days_in_month)))
    daily_burn = spent / elapsed
    projected = daily_burn * days_in_month
    status = "over_budget" if (budget > 0 and projected > budget * 1.05) else "watch" if (budget > 0 and projected > budget) else "on_track"
    return {
        "spend_to_date": round(spent, 2),
        "daily_burn_rate": round(daily_burn, 2),
        "projected_month_end": round(projected, 2),
        "monthly_budget": round(budget, 2),
        "projected_variance": round(projected - budget, 2),
        "status": status,
    }
