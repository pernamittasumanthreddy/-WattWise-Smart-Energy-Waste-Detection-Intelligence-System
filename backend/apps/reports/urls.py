from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.reports.views import EnergyReportViewSet

router = DefaultRouter()
router.register("", EnergyReportViewSet, basename="report")

urlpatterns = [path("", include(router.urls))]
