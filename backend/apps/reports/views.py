from django.http import FileResponse
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.buildings.models import Building
from apps.common.permissions import OrgScopedQuerySetMixin
from apps.common.utils import log_audit
from apps.reports.generators import build_report_file
from apps.reports.models import EnergyReport


class EnergyReportSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True)
    building_name = serializers.CharField(source="building.name", read_only=True, default="All Buildings")
    generated_by_name = serializers.CharField(source="generated_by.full_name", read_only=True, default=None)
    report_type_label = serializers.CharField(source="get_report_type_display", read_only=True)

    class Meta:
        model = EnergyReport
        fields = [
            "id",
            "organization",
            "organization_name",
            "building",
            "building_name",
            "generated_by",
            "generated_by_name",
            "title",
            "report_type",
            "report_type_label",
            "file_format",
            "date_start",
            "date_end",
            "summary_data",
            "created_at",
        ]
        read_only_fields = ["id", "generated_by", "summary_data", "created_at"]


class EnergyReportViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    queryset = EnergyReport.objects.select_related("organization", "building", "generated_by")
    serializer_class = EnergyReportSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["report_type", "file_format", "building", "organization"]
    search_fields = ["title"]

    @action(detail=False, methods=["post"])
    def generate(self, request):
        building_id = request.data.get("building") or None
        building = Building.objects.filter(id=building_id).first() if building_id else None
        org = building.organization if building else request.user.primary_organization
        if not org:
            return Response(
                {"error": True, "message": "No organization available for report generation."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        report_type = request.data.get("report_type", "monthly")
        file_format = request.data.get("file_format", "pdf")
        title = request.data.get("title") or f"{report_type.replace('_', ' ').title()} Energy Report"
        report = EnergyReport.objects.create(
            organization=org,
            building=building,
            generated_by=request.user,
            title=title,
            report_type=report_type,
            file_format=file_format,
            date_start=request.data.get("date_start") or None,
            date_end=request.data.get("date_end") or None,
        )
        build_report_file(report)
        log_audit(
            request.user,
            "report.generated",
            "EnergyReport",
            report.id,
            {"report_type": report_type, "format": file_format},
            org,
            request,
        )
        return Response(EnergyReportSerializer(report).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        report = self.get_object()
        if not report.file:
            build_report_file(report)
        content_types = {
            "pdf": "application/pdf",
            "csv": "text/csv",
            "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        }
        return FileResponse(
            report.file.open("rb"),
            as_attachment=True,
            filename=report.file.name.split("/")[-1],
            content_type=content_types.get(report.file_format, "application/octet-stream"),
        )
