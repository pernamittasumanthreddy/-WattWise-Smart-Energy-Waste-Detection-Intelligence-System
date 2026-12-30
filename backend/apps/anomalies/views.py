from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.anomalies.models import AnomalyDetection, AnomalyReview, WasteFinding
from apps.anomalies.serializers import (
    AnomalyDetectionSerializer,
    AnomalyReviewSerializer,
    WasteFindingSerializer,
)
from apps.buildings.models import Building
from apps.common.permissions import (
    ANALYST_ROLES,
    OrgScopedQuerySetMixin,
    get_user_organization_ids,
    is_super_admin,
    user_role,
)
from apps.common.utils import log_audit, notify_users
from apps.accounts.models import User


class AnomalyDetectionViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    org_lookup = "building__organization_id"
    queryset = AnomalyDetection.objects.select_related(
        "building", "building__organization", "floor", "zone", "equipment", "model_version"
    ).prefetch_related("reviews", "reviews__reviewer")
    serializer_class = AnomalyDetectionSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["building", "floor", "zone", "equipment", "severity", "status", "is_synthetic"]
    search_fields = ["summary", "building__name", "zone__name", "equipment__name"]
    ordering_fields = ["detected_at", "anomaly_score", "observed_kwh", "severity", "status"]

    @action(detail=True, methods=["post"])
    def review(self, request, pk=None):
        anomaly = self.get_object()
        serializer = AnomalyReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        decision = serializer.validated_data["decision"]
        review = AnomalyReview.objects.create(
            anomaly=anomaly,
            reviewer=request.user,
            decision=decision,
            notes=serializer.validated_data.get("notes", ""),
            root_cause_notes=serializer.validated_data.get("root_cause_notes", ""),
            feedback_for_retraining=(
                decision == "false_positive" or serializer.validated_data.get("feedback_for_retraining", False)
            ),
        )
        status_map = {
            "confirmed": "open",
            "investigating": "investigating",
            "resolved": "resolved",
            "false_positive": "false_positive",
        }
        anomaly.status = status_map.get(decision, anomaly.status)
        anomaly.save(update_fields=["status"])
        anomaly._prefetched_objects_cache = {}
        log_audit(
            request.user,
            "anomaly.reviewed",
            "AnomalyDetection",
            anomaly.id,
            {"decision": decision, "false_positive": review.feedback_for_retraining},
            anomaly.building.organization,
            request,
        )
        return Response(AnomalyDetectionSerializer(anomaly).data)

    @action(detail=False, methods=["post"])
    def run(self, request):
        if user_role(request.user) not in ANALYST_ROLES:
            raise PermissionDenied("Your role cannot execute anomaly detection runs.")
        from ml_engine.pipelines.orchestrator import run_anomaly_detection_pipeline, run_waste_detection_pipeline

        building_id = request.data.get("building")
        contamination = float(request.data.get("contamination", 0.06))
        contamination = max(0.01, min(0.25, contamination))
        buildings = Building.objects.all()
        if not is_super_admin(request.user):
            buildings = buildings.filter(organization_id__in=get_user_organization_ids(request.user))
        if building_id:
            buildings = buildings.filter(id=building_id)
        if not buildings.exists():
            return Response(
                {"error": True, "message": "No accessible buildings found for anomaly detection."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        res = run_anomaly_detection_pipeline(list(buildings), contamination=contamination, user=request.user)
        waste_res = run_waste_detection_pipeline(list(buildings))

        if res["created_count"] > 0:
            org = buildings.first().organization
            recipients = User.objects.filter(primary_organization=org, is_active=True)[:10]
            notify_users(
                recipients,
                f"Anomaly scan detected {res['created_count']} unusual reading(s)",
                f"Isolation Forest model {res.get('model_version', '')} scanned {res['analyzed_rows']} readings "
                f"and flagged {res['created_count']} unusual consumption events and {waste_res['created_count']} waste findings.",
                category="anomaly",
                severity="warning" if res["created_count"] < 10 else "high",
                link="/anomalies",
                organization=org,
            )

        log_audit(
            request.user,
            "anomaly.detection_run",
            "MLModelVersion",
            res.get("model_version_id", ""),
            {**res, "waste_findings_created": waste_res["created_count"]},
            buildings.first().organization,
            request,
        )
        return Response({**res, "waste_findings_created": waste_res["created_count"]})


class WasteFindingViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    org_lookup = "building__organization_id"
    queryset = WasteFinding.objects.select_related(
        "building", "building__organization", "floor", "zone", "equipment"
    )
    serializer_class = WasteFindingSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["building", "pattern_type", "classification", "severity", "status", "is_synthetic"]
    search_fields = ["building__name", "suggested_investigation", "evidence_summary", "equipment__name"]
    ordering_fields = ["detected_date", "estimated_excess_kwh", "estimated_excess_cost", "severity"]

    @action(detail=False, methods=["post"])
    def scan(self, request):
        if user_role(request.user) not in ANALYST_ROLES:
            raise PermissionDenied("Your role cannot execute waste scans.")
        from ml_engine.pipelines.orchestrator import run_waste_detection_pipeline

        building_id = request.data.get("building")
        buildings = Building.objects.all()
        if not is_super_admin(request.user):
            buildings = buildings.filter(organization_id__in=get_user_organization_ids(request.user))
        if building_id:
            buildings = buildings.filter(id=building_id)
        res = run_waste_detection_pipeline(list(buildings))
        return Response(res)

    @action(detail=True, methods=["post"])
    def update_status(self, request, pk=None):
        finding = self.get_object()
        new_status = request.data.get("status")
        classification = request.data.get("classification")
        valid_statuses = {c[0] for c in WasteFinding.STATUS_CHOICES}
        if new_status and new_status in valid_statuses:
            finding.status = new_status
        if new_status == "confirmed":
            finding.classification = "confirmed_waste"
        elif classification in {"possible_waste", "confirmed_waste"}:
            finding.classification = classification
        finding.save()
        log_audit(
            request.user,
            "waste_finding.updated",
            "WasteFinding",
            finding.id,
            {"status": finding.status, "classification": finding.classification},
            finding.building.organization,
            request,
        )
        return Response(self.get_serializer(finding).data)
