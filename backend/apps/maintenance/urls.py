from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.maintenance.views import MaintenanceRecordViewSet, MaintenanceTaskViewSet

router = DefaultRouter()
router.register("tasks", MaintenanceTaskViewSet, basename="maintenance-task")
router.register("records", MaintenanceRecordViewSet, basename="maintenance-record")

urlpatterns = [path("", include(router.urls))]
