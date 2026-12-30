from django.urls import path

from apps.analytics.views import (
    BuildingComparisonView,
    CostAnalyticsView,
    DashboardAnalyticsView,
    HourlyProfileView,
)

urlpatterns = [
    path("dashboard/", DashboardAnalyticsView.as_view(), name="analytics-dashboard"),
    path("building-comparison/", BuildingComparisonView.as_view(), name="analytics-building-comparison"),
    path("cost/", CostAnalyticsView.as_view(), name="analytics-cost"),
    path("hourly-profile/", HourlyProfileView.as_view(), name="analytics-hourly-profile"),
]
