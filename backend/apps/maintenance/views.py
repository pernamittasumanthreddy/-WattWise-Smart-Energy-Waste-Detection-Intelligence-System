from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.common.permissions import OrgScopedQuerySetMixin
from apps.common.utils import log_audit, notify_users
from apps.maintenance.models import MaintenanceRecord, MaintenanceTask


class MaintenanceRecordSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source="building.name", read_only=True)
    equipment_name = serializers.CharField(source="equipment.name", read_only=True, default=None)
    performed_by_name = serializers.CharField(source="performed_by.full_name", read_only=True, default=None)

    class Meta:
        model = MaintenanceRecord
        fields = [
            "id",
            "task",
            "building",
            "building_name",
            "equipment",
            "equipment_name",
            "performed_by",
            "performed_by_name",
            "service_date",
            "issue_summary",
            "action_taken",
            "cost",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class MaintenanceTaskSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source="building.name", read_only=True)
    equipment_name = serializers.CharField(source="equipment.name", read_only=True, default=None)
    assigned_to_name = serializers.CharField(source="assigned_to.full_name", read_only=True, default=None)
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True, default=None)
    anomaly_summary = serializers.CharField(source="anomaly.summary", read_only=True, default=None)
    records = MaintenanceRecordSerializer(many=True, read_only=True)

    class Meta:
        model = MaintenanceTask
        fields = [
            "id",
            "building",
            "building_name",
            "equipment",
            "equipment_name",
            "anomaly",
            "anomaly_summary",
            "title",
            "description",
            "assigned_to",
            "assigned_to_name",
            "created_by",
            "created_by_name",
            "priority",
            "status",
            "due_date",
            "completed_at",
            "estimated_cost",
            "records",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "created_at", "updated_at"]


class MaintenanceTaskViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    org_lookup = "building__organization_id"
    queryset = MaintenanceTask.objects.select_related(
        "building", "building__organization", "equipment", "anomaly", "assigned_to", "created_by"
    ).prefetch_related("records", "records__performed_by")
    serializer_class = MaintenanceTaskSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["building", "equipment", "assigned_to", "priority", "status"]
    search_fields = ["title", "description", "building__name", "equipment__name"]
    ordering_fields = ["due_date", "priority", "status", "created_at"]

    def perform_create(self, serializer):
        task = serializer.save(created_by=self.request.user)
        if task.assigned_to:
            notify_users(
                [task.assigned_to],
                f"New maintenance task: {task.title}",
                f"Assigned in {task.building.name} (priority: {task.priority}).",
                category="maintenance",
                severity="warning" if task.priority in ("high", "critical") else "info",
                link="/maintenance",
                organization=task.building.organization,
            )
        log_audit(
            self.request.user,
            "maintenance.task_created",
            "MaintenanceTask",
            task.id,
            {"title": task.title, "priority": task.priority},
            task.building.organization,
            self.request,
        )

    def perform_update(self, serializer):
        task = serializer.save()
        if task.status == "completed" and not task.completed_at:
            task.completed_at = timezone.now()
            task.save(update_fields=["completed_at"])
        if task.equipment and task.status == "completed":
            task.equipment.last_maintenance_date = timezone.now().date()
            task.equipment.save(update_fields=["last_maintenance_date"])
        log_audit(
            self.request.user,
            "maintenance.task_updated",
            "MaintenanceTask",
            task.id,
            {"title": task.title, "status": task.status},
            task.building.organization,
            self.request,
        )


class MaintenanceRecordViewSet(OrgScopedQuerySetMixin, viewsets.ModelViewSet):
    org_lookup = "building__organization_id"
    queryset = MaintenanceRecord.objects.select_related(
        "building", "building__organization", "equipment", "performed_by", "task"
    )
    serializer_class = MaintenanceRecordSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["building", "equipment", "task"]
    search_fields = ["issue_summary", "action_taken", "notes"]

    def perform_create(self, serializer):
        record = serializer.save(performed_by=self.request.user)
        if record.equipment:
            record.equipment.last_maintenance_date = record.service_date
            record.equipment.save(update_fields=["last_maintenance_date"])
        log_audit(
            self.request.user,
            "maintenance.record_created",
            "MaintenanceRecord",
            record.id,
            {"issue": record.issue_summary},
            record.building.organization,
            self.request,
        )
