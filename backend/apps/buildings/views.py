from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.buildings.models import Building, Floor, Room, Zone
from apps.buildings.serializers import (
    BuildingSerializer,
    FloorSerializer,
    RoomSerializer,
    ZoneSerializer,
)
from apps.common.permissions import (
    MANAGER_ROLES,
    OrgScopedQuerySetMixin,
    ReadOnlyOrRoles,
)
from apps.common.utils import log_audit
from apps.energy.models import EnergyReading


class BuildingViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    queryset = Building.objects.select_related("organization", "tariff").annotate(
        floor_count=Count("floors", distinct=True),
        equipment_count=Count("equipment", distinct=True),
        total_kwh=Coalesce(Sum("energy_readings__kwh"), 0.0),
        open_anomalies=Count(
            "anomalies", filter=Q(anomalies__status="open"), distinct=True
        ),
    ).order_by("name")
    serializer_class = BuildingSerializer
    permission_classes = [ReadOnlyOrRoles]
    write_roles = MANAGER_ROLES
    filterset_fields = ["organization", "building_type", "is_active", "city"]
    search_fields = ["name", "code", "address", "city", "category"]
    ordering_fields = ["name", "area_sqm", "monthly_target_kwh", "created_at"]

    def perform_create(self, serializer):
        org = serializer.validated_data.get("organization") or self.request.user.primary_organization
        building = serializer.save(organization=org)
        log_audit(
            self.request.user,
            "building.created",
            "Building",
            building.id,
            {"name": building.name, "type": building.building_type},
            org,
            self.request,
        )

    def perform_update(self, serializer):
        building = serializer.save()
        log_audit(
            self.request.user,
            "building.updated",
            "Building",
            building.id,
            {"name": building.name},
            building.organization,
            self.request,
        )

    def perform_destroy(self, instance):
        log_audit(
            self.request.user,
            "building.deleted",
            "Building",
            instance.id,
            {"name": instance.name},
            instance.organization,
            self.request,
        )
        instance.delete()

    @action(detail=False, methods=["get"])
    def benchmarks(self, request):
        from apps.buildings.benchmarking import compute_building_benchmarks

        return Response(compute_building_benchmarks(list(self.get_queryset())))

    @action(detail=True, methods=["get"])
    def analytics(self, request, pk=None):
        building = self.get_object()
        readings = EnergyReading.objects.filter(building=building)
        total_kwh = readings.aggregate(total=Coalesce(Sum("kwh"), 0.0))["total"]
        floor_data = list(
            Floor.objects.filter(building=building)
            .annotate(total_kwh=Coalesce(Sum("energy_readings__kwh"), 0.0))
            .values("id", "name", "floor_number", "total_kwh", "monthly_target_kwh")
        )
        rate = float(building.tariff.base_rate_per_kwh) if building.tariff else 0.15
        target = float(building.monthly_target_kwh)
        return Response(
            {
                "building_id": building.id,
                "building_name": building.name,
                "total_kwh": round(float(total_kwh), 2),
                "estimated_cost": round(float(total_kwh) * rate, 2),
                "monthly_target_kwh": target,
                "floors": floor_data,
            }
        )


class FloorViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    org_lookup = "building__organization_id"
    queryset = Floor.objects.select_related("building", "building__organization").annotate(
        zone_count=Count("zones", distinct=True),
        total_kwh=Coalesce(Sum("energy_readings__kwh"), 0.0),
    ).order_by("building__name", "floor_number")
    serializer_class = FloorSerializer
    permission_classes = [ReadOnlyOrRoles]
    write_roles = MANAGER_ROLES
    filterset_fields = ["building", "floor_number"]
    search_fields = ["name", "building__name"]


class ZoneViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    org_lookup = "floor__building__organization_id"
    queryset = Zone.objects.select_related(
        "floor", "floor__building", "floor__building__organization"
    ).annotate(
        room_count=Count("rooms", distinct=True),
        equipment_count=Count("equipment", distinct=True),
        total_kwh=Coalesce(Sum("energy_readings__kwh"), 0.0),
    ).order_by("floor__building__name", "floor__floor_number", "name")
    serializer_class = ZoneSerializer
    permission_classes = [ReadOnlyOrRoles]
    write_roles = MANAGER_ROLES
    filterset_fields = ["floor", "floor__building", "zone_type"]
    search_fields = ["name", "zone_type", "floor__name", "floor__building__name"]


class RoomViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    org_lookup = "zone__floor__building__organization_id"
    queryset = Room.objects.select_related("zone", "zone__floor", "zone__floor__building")
    serializer_class = RoomSerializer
    permission_classes = [ReadOnlyOrRoles]
    write_roles = MANAGER_ROLES
    filterset_fields = ["zone", "zone__floor", "zone__floor__building"]
    search_fields = ["name", "room_number", "zone__name"]
