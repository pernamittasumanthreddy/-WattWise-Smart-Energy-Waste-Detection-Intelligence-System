from rest_framework import status, viewsets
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
from apps.predictions.models import MLModelVersion, Prediction
from apps.predictions.serializers import MLModelVersionSerializer, PredictionSerializer


class MLModelVersionViewSet(OrgScopedQuerySetMixin, viewsets.ReadOnlyModelViewSet):
    queryset = MLModelVersion.objects.select_related("trained_by", "organization")
    serializer_class = MLModelVersionSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["task", "model_type", "is_active"]
    search_fields = ["name", "version", "dataset_summary"]


class PredictionViewSet(OrgScopedQuerySetMixin, viewsets.ReadOnlyModelViewSet):
    org_lookup = "building__organization_id"
    queryset = Prediction.objects.select_related(
        "building", "building__organization", "model_version"
    )
    serializer_class = PredictionSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["building", "horizon", "model_version"]
    ordering_fields = ["target_timestamp", "predicted_kwh", "created_at"]

    @action(detail=False, methods=["post"])
    def train(self, request):
        if user_role(request.user) not in ANALYST_ROLES:
            raise PermissionDenied("Your role cannot train ML prediction models.")
        from ml_engine.pipelines.orchestrator import train_and_forecast_pipeline

        building_id = request.data.get("building")
        buildings = Building.objects.all()
        if not is_super_admin(request.user):
            buildings = buildings.filter(organization_id__in=get_user_organization_ids(request.user))
        if building_id:
            buildings = buildings.filter(id=building_id)
        if not buildings.exists():
            return Response(
                {"error": True, "message": "No accessible buildings found for training."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result = train_and_forecast_pipeline(list(buildings), user=request.user)
        log_audit(
            request.user,
            "ml.prediction_trained",
            "MLModelVersion",
            result.get("best_model_id", ""),
            {
                "best_model": result.get("best_model_type"),
                "buildings_processed": result.get("buildings_processed"),
                "predictions_created": result.get("predictions_created"),
            },
            buildings.first().organization,
            request,
        )
        return Response(result)

    @action(detail=False, methods=["get"])
    def comparison(self, request):
        qs = MLModelVersion.objects.filter(task="consumption_prediction")
        if not is_super_admin(request.user):
            qs = qs.filter(organization_id__in=get_user_organization_ids(request.user))
        models_data = MLModelVersionSerializer(qs[:20], many=True).data
        return Response({"models": models_data})

    @action(detail=False, methods=["get"])
    def drift(self, request):
        from apps.energy.models import EnergyReading
        from ml_engine.evaluation.drift import detect_consumption_drift

        building_id = request.query_params.get("building")
        qs = EnergyReading.objects.all()
        if not is_super_admin(request.user):
            qs = qs.filter(building__organization_id__in=get_user_organization_ids(request.user))
        if building_id:
            qs = qs.filter(building_id=building_id)
        vals = list(qs.order_by("timestamp").values_list("kwh", flat=True))
        if len(vals) < 20:
            return Response(detect_consumption_drift(vals, []))
        split = int(len(vals) * 0.7)
        return Response(detect_consumption_drift(vals[:split], vals[split:]))
