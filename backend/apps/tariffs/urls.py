from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.tariffs.views import EnergyTariffViewSet, UtilityBillViewSet

router = DefaultRouter()
router.register("bills", UtilityBillViewSet, basename="utility-bill")
router.register("", EnergyTariffViewSet, basename="tariff")

urlpatterns = [path("", include(router.urls))]
