from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.anomalies.views import AnomalyDetectionViewSet, WasteFindingViewSet

router = DefaultRouter()
router.register("waste", WasteFindingViewSet, basename="waste-finding")
router.register("", AnomalyDetectionViewSet, basename="anomaly")

urlpatterns = [path("", include(router.urls))]
