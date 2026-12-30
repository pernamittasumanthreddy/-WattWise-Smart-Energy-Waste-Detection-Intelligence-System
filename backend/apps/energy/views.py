import csv
import io

from django.conf import settings
from django.db.models import Avg, Count, Max, Min, Sum
from django.db.models.functions import TruncDate, TruncMonth, TruncWeek
from django.http import HttpResponse
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.buildings.models import Building
from apps.common.permissions import (
    ANALYST_ROLES,
    OrgScopedQuerySetMixin,
    user_role,
)
from apps.common.utils import log_audit, validate_upload_extension
from apps.energy.importers import process_energy_import
from apps.energy.models import DatasetImport, EnergyReading
from apps.energy.serializers import DatasetImportSerializer, EnergyReadingSerializer


class EnergyReadingViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    org_lookup = "building__organization_id"
    queryset = EnergyReading.objects.select_related(
        "building", "building__organization", "floor", "zone", "equipment"
    )
    serializer_class = EnergyReadingSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["building", "floor", "zone", "equipment", "source", "is_synthetic"]
    search_fields = ["building__name", "zone__name", "equipment__name", "notes"]
    ordering_fields = ["timestamp", "kwh", "power_kw", "created_at"]

    def get_queryset(self):
        qs = super().get_queryset()
        start = self.request.query_params.get("start_date")
        end = self.request.query_params.get("end_date")
        if start:
            qs = qs.filter(timestamp__date__gte=start)
        if end:
            qs = qs.filter(timestamp__date__lte=end)
        return qs

    def perform_create(self, serializer):
        reading = serializer.save(source="manual")
        log_audit(
            self.request.user,
            "reading.created",
            "EnergyReading",
            reading.id,
            {"building": reading.building.name, "kwh": reading.kwh},
            reading.building.organization,
            self.request,
        )

    @action(detail=False, methods=["get"])
    def summary(self, request):
        qs = self.get_queryset()
        granularity = request.query_params.get("granularity", "day")
        stats = qs.aggregate(
            total_kwh=Sum("kwh"),
            avg_kwh=Avg("kwh"),
            max_kwh=Max("kwh"),
            min_kwh=Min("kwh"),
            count=Count("id"),
        )
        trunc_map = {
            "day": TruncDate("timestamp"),
            "week": TruncWeek("timestamp"),
            "month": TruncMonth("timestamp"),
        }
        trunc_expr = trunc_map.get(granularity, TruncDate("timestamp"))
        series = list(
            qs.annotate(period=trunc_expr)
            .values("period")
            .annotate(total_kwh=Sum("kwh"), avg_kwh=Avg("kwh"), count=Count("id"))
            .order_by("period")[:366]
        )
        for item in series:
            if item["period"]:
                item["period"] = str(item["period"])
            item["total_kwh"] = round(float(item["total_kwh"] or 0), 2)
            item["avg_kwh"] = round(float(item["avg_kwh"] or 0), 2)

        return Response(
            {
                "total_kwh": round(float(stats["total_kwh"] or 0), 2),
                "avg_kwh": round(float(stats["avg_kwh"] or 0), 2),
                "max_kwh": round(float(stats["max_kwh"] or 0), 2),
                "min_kwh": round(float(stats["min_kwh"] or 0), 2),
                "reading_count": stats["count"] or 0,
                "granularity": granularity,
                "series": series,
            }
        )

    @action(detail=False, methods=["get"])
    def quality(self, request):
        from apps.energy.quality import compute_data_quality_score

        return Response(compute_data_quality_score(self.get_queryset()))

    @action(detail=False, methods=["get"])
    def sample_template(self, request):
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(
            ["timestamp", "building", "floor", "zone", "equipment", "kwh", "voltage", "current", "power_kw", "power_factor", "operating_state"]
        )
        writer.writerow(
            ["2026-12-01T09:00:00Z", "EcoTower HQ", "Floor 1", "North Wing", "Main HVAC Chiller", "48.6", "230.2", "211.3", "48.6", "0.94", "running"]
        )
        writer.writerow(
            ["2026-12-01T10:00:00Z", "EcoTower HQ", "Floor 1", "North Wing", "Main HVAC Chiller", "52.1", "229.8", "226.7", "52.1", "0.95", "running"]
        )
        resp = HttpResponse(buf.getvalue(), content_type="text/csv")
        resp["Content-Disposition"] = 'attachment; filename="wattwise_energy_template.csv"'
        return resp


class DatasetImportViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    queryset = DatasetImport.objects.select_related("organization", "building", "uploaded_by")
    serializer_class = DatasetImportSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filterset_fields = ["organization", "building", "status", "is_synthetic"]
    search_fields = ["file_name", "notes"]
    http_method_names = ["get", "post", "delete", "head", "options"]

    def create(self, request, *args, **kwargs):
        if user_role(request.user) not in ANALYST_ROLES:
            raise PermissionDenied("Your role cannot upload electricity datasets.")

        uploaded = request.FILES.get("file")
        if not uploaded:
            return Response(
                {"error": True, "message": "Please attach a CSV or Excel file using the 'file' field."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if uploaded.size > settings.MAX_IMPORT_FILE_SIZE_BYTES:
            return Response(
                {"error": True, "message": "File exceeds the 20 MB upload limit."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            validate_upload_extension(uploaded.name)
        except Exception as exc:
            return Response({"error": True, "message": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        building_id = request.data.get("building")
        building = Building.objects.filter(id=building_id).first() if building_id else None
        org = building.organization if building else request.user.primary_organization
        if org is None:
            return Response(
                {"error": True, "message": "No organization associated with this import."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        is_synthetic = str(request.data.get("is_synthetic", "false")).lower() in ("true", "1", "yes")
        file_bytes = uploaded.read()
        uploaded.seek(0)

        imp = DatasetImport.objects.create(
            organization=org,
            building=building,
            uploaded_by=request.user,
            file=uploaded,
            file_name=uploaded.name,
            file_type="csv" if uploaded.name.lower().endswith(".csv") else "xlsx",
            is_synthetic=is_synthetic,
            notes=str(request.data.get("notes", "")),
        )
        process_energy_import(imp, file_bytes, default_building=building, is_synthetic=is_synthetic)

        log_audit(
            request.user,
            "dataset.imported",
            "DatasetImport",
            imp.id,
            {
                "file_name": imp.file_name,
                "imported": imp.imported_rows,
                "duplicates": imp.duplicate_rows,
                "failed": imp.failed_rows,
            },
            org,
            request,
        )
        return Response(DatasetImportSerializer(imp).data, status=status.HTTP_201_CREATED)
