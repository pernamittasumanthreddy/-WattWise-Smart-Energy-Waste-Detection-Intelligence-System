from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.predictions.views import MLModelVersionViewSet, PredictionViewSet

router = DefaultRouter()
router.register("models", MLModelVersionViewSet, basename="ml-model")
router.register("", PredictionViewSet, basename="prediction")

urlpatterns = [path("", include(router.urls))]
