from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce
from rest_framework import viewsets

from apps.common.permissions import (
    MANAGER_ROLES,
    OrgScopedQuerySetMixin,
    ReadOnlyOrRoles,
)
from apps.common.utils import log_audit
from apps.equipment.models import EnergyMeter, Equipment
from apps.equipment.serializers import EnergyMeterSerializer, EquipmentSerializer


class EquipmentViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    org_lookup = "building__organization_id"
    queryset = Equipment.objects.select_related(
        "building", "building__organization", "floor", "zone"
    ).annotate(
        actual_kwh=Coalesce(Sum("energy_readings__kwh"), 0.0),
        anomaly_count=Count("anomalies", filter=Q(anomalies__status="open"), distinct=True),
    ).order_by("building__name", "name")
    serializer_class = EquipmentSerializer
    permission_classes = [ReadOnlyOrRoles]
    write_roles = MANAGER_ROLES
    filterset_fields = ["building", "floor", "zone", "category", "status"]
    search_fields = ["name", "asset_tag", "manufacturer", "model_number", "building__name"]
    ordering_fields = ["name", "rated_power_kw", "expected_monthly_kwh", "status", "created_at"]

    def perform_create(self, serializer):
        eq = serializer.save()
        log_audit(
            self.request.user,
            "equipment.created",
            "Equipment",
            eq.id,
            {"name": eq.name, "category": eq.category},
            eq.building.organization,
            self.request,
        )

    def perform_update(self, serializer):
        eq = serializer.save()
        log_audit(
            self.request.user,
            "equipment.updated",
            "Equipment",
            eq.id,
            {"name": eq.name, "status": eq.status},
            eq.building.organization,
            self.request,
        )


class EnergyMeterViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    org_lookup = "building__organization_id"
    queryset = EnergyMeter.objects.select_related("building", "floor", "zone")
    serializer_class = EnergyMeterSerializer
    permission_classes = [ReadOnlyOrRoles]
    write_roles = MANAGER_ROLES
    filterset_fields = ["building", "floor", "zone", "is_active"]
    search_fields = ["meter_id", "name", "building__name"]
