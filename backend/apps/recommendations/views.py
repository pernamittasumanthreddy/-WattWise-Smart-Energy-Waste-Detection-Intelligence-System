from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.buildings.models import Building
from apps.common.permissions import (
    ANALYST_ROLES,
    OrgScopedQuerySetMixin,
    get_user_organization_ids,
    is_super_admin,
    user_role,
)
from apps.common.utils import log_audit
from apps.recommendations.models import Recommendation


class RecommendationSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source="building.name", read_only=True)
    zone_name = serializers.CharField(source="zone.name", read_only=True, default=None)
    equipment_name = serializers.CharField(source="equipment.name", read_only=True, default=None)

    class Meta:
        model = Recommendation
        fields = [
            "id",
            "building",
            "building_name",
            "floor",
            "zone",
            "zone_name",
            "equipment",
            "equipment_name",
            "category",
            "title",
            "problem_detected",
            "suggested_action",
            "expected_benefit",
            "estimated_kwh_savings",
            "estimated_cost_savings",
            "tariff_rate_used",
            "currency",
            "assumptions",
            "priority",
            "difficulty",
            "status",
            "implemented_at",
            "is_synthetic_basis",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class RecommendationViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    org_lookup = "building__organization_id"
    queryset = Recommendation.objects.select_related(
        "building", "building__organization", "floor", "zone", "equipment"
    )
    serializer_class = RecommendationSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["building", "priority", "difficulty", "status", "category"]
    search_fields = ["title", "problem_detected", "suggested_action", "building__name"]
    ordering_fields = ["estimated_kwh_savings", "estimated_cost_savings", "priority", "created_at"]

    def perform_update(self, serializer):
        rec = serializer.save()
        if rec.status == "implemented" and not rec.implemented_at:
            rec.implemented_at = timezone.now()
            rec.save(update_fields=["implemented_at"])
        log_audit(
            self.request.user,
            "recommendation.updated",
            "Recommendation",
            rec.id,
            {"status": rec.status, "title": rec.title},
            rec.building.organization,
            self.request,
        )

    @action(detail=False, methods=["post"])
    def generate(self, request):
        if user_role(request.user) not in ANALYST_ROLES:
            raise PermissionDenied("Your role cannot trigger recommendation generation.")
        from ml_engine.recommendation_engine.engine import generate_recommendations_for_buildings

        building_id = request.data.get("building")
        buildings = Building.objects.all()
        if not is_super_admin(request.user):
            buildings = buildings.filter(organization_id__in=get_user_organization_ids(request.user))
        if building_id:
            buildings = buildings.filter(id=building_id)
        res = generate_recommendations_for_buildings(list(buildings))
        if buildings.exists():
            log_audit(
                request.user,
                "recommendation.generated",
                "Recommendation",
                "",
                res,
                buildings.first().organization,
                request,
            )
        return Response(res)
