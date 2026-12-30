from django.urls import path

from apps.analytics.views import (
    BuildingComparisonView,
    CostAnalyticsView,
    DashboardAnalyticsView,
)

urlpatterns = [
    path("dashboard/", DashboardAnalyticsView.as_view(), name="analytics-dashboard"),
    path("building-comparison/", BuildingComparisonView.as_view(), name="analytics-building-comparison"),
    path("cost/", CostAnalyticsView.as_view(), name="analytics-cost"),
]
