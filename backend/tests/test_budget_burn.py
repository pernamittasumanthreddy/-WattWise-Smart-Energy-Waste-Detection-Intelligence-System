from apps.tariffs.budget import project_monthly_budget


def test_budget_burn_projection():
    res = project_monthly_budget(3000.0, 5000.0, day_of_month=15, days_in_month=30)
    assert res["daily_burn_rate"] == 200.0
    assert res["projected_month_end"] == 6000.0
    assert res["status"] == "over_budget"
