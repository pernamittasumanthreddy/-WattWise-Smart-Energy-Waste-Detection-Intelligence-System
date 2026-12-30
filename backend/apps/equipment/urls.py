from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.equipment.views import EnergyMeterViewSet, EquipmentViewSet

router = DefaultRouter()
router.register("equipment", EquipmentViewSet, basename="equipment")
router.register("meters", EnergyMeterViewSet, basename="meter")

urlpatterns = [path("", include(router.urls))]
