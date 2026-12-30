from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.energy.views import DatasetImportViewSet, EnergyReadingViewSet

router = DefaultRouter()
router.register("readings", EnergyReadingViewSet, basename="energy-reading")
router.register("imports", DatasetImportViewSet, basename="dataset-import")

urlpatterns = [path("", include(router.urls))]
