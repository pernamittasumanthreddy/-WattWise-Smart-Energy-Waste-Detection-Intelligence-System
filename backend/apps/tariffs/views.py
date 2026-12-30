from decimal import Decimal
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.common.permissions import (
    ADMIN_ROLES,
    MANAGER_ROLES,
    OrgScopedQuerySetMixin,
    ReadOnlyOrRoles,
)
from apps.common.utils import log_audit
from apps.tariffs.models import EnergyTariff, UtilityBill


class EnergyTariffSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True)

    class Meta:
        model = EnergyTariff
        fields = [
            "id",
            "organization",
            "organization_name",
            "name",
            "currency",
            "base_rate_per_kwh",
            "peak_rate_per_kwh",
            "off_peak_rate_per_kwh",
            "peak_start_hour",
            "peak_end_hour",
            "demand_charge_per_kw",
            "fixed_monthly_charge",
            "slabs",
            "is_default",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_slabs(self, value):
        if not value:
            return []
        if not isinstance(value, list):
            raise serializers.ValidationError("Slabs must be a list of tier objects.")
        for idx, slab in enumerate(value):
            if not isinstance(slab, dict) or "rate" not in slab:
                raise serializers.ValidationError(f"Slab {idx + 1} must include a numeric 'rate'.")
            if float(slab["rate"]) < 0:
                raise serializers.ValidationError(f"Slab {idx + 1} rate must be non-negative.")
        return value


class UtilityBillSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source="building.name", read_only=True)
    tariff_name = serializers.CharField(source="tariff.name", read_only=True, default=None)
    variance_amount = serializers.SerializerMethodField()

    class Meta:
        model = UtilityBill
        fields = [
            "id",
            "organization",
            "building",
            "building_name",
            "tariff",
            "tariff_name",
            "billing_period_start",
            "billing_period_end",
            "recorded_kwh",
            "recorded_amount",
            "estimated_amount",
            "variance_amount",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "estimated_amount", "created_at"]

    def get_variance_amount(self, obj) -> float:
        return round(float(obj.recorded_amount) - float(obj.estimated_amount), 2)


class EnergyTariffViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    queryset = EnergyTariff.objects.select_related("organization")
    serializer_class = EnergyTariffSerializer
    permission_classes = [ReadOnlyOrRoles]
    write_roles = ADMIN_ROLES
    filterset_fields = ["organization", "is_active", "is_default"]
    search_fields = ["name", "currency"]

    def perform_create(self, serializer):
        org = serializer.validated_data.get("organization") or self.request.user.primary_organization
        tariff = serializer.save(organization=org)
        if tariff.is_default:
            EnergyTariff.objects.filter(organization=org).exclude(id=tariff.id).update(is_default=False)
        log_audit(self.request.user, "tariff.created", "EnergyTariff", tariff.id, {"name": tariff.name}, org, self.request)

    def perform_update(self, serializer):
        tariff = serializer.save()
        if tariff.is_default:
            EnergyTariff.objects.filter(organization=tariff.organization).exclude(id=tariff.id).update(is_default=False)
        log_audit(self.request.user, "tariff.updated", "EnergyTariff", tariff.id, {"name": tariff.name}, tariff.organization, self.request)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def estimate(self, request, pk=None):
        tariff = self.get_object()
        kwh = float(request.data.get("kwh", 0))
        include_fixed = bool(request.data.get("include_fixed", False))
        return Response(tariff.calculate_cost(kwh, include_fixed=include_fixed))


class UtilityBillViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    queryset = UtilityBill.objects.select_related("building", "tariff", "organization")
    serializer_class = UtilityBillSerializer
    permission_classes = [ReadOnlyOrRoles]
    write_roles = MANAGER_ROLES
    filterset_fields = ["organization", "building", "tariff"]

    def _compute_estimate(self, bill):
        tariff = bill.tariff or bill.building.tariff or EnergyTariff.objects.filter(
            organization=bill.organization, is_default=True
        ).first()
        if tariff:
            calc = tariff.calculate_cost(float(bill.recorded_kwh), include_fixed=True)
            return Decimal(str(calc["total_cost"]))
        return Decimal(str(round(float(bill.recorded_kwh) * 0.15, 2)))

    def perform_create(self, serializer):
        building = serializer.validated_data["building"]
        bill = serializer.save(organization=building.organization)
        bill.estimated_amount = self._compute_estimate(bill)
        bill.save(update_fields=["estimated_amount"])
        log_audit(self.request.user, "bill.created", "UtilityBill", bill.id, {"building": building.name}, building.organization, self.request)

    def perform_update(self, serializer):
        bill = serializer.save()
        bill.estimated_amount = self._compute_estimate(bill)
        bill.save(update_fields=["estimated_amount"])
