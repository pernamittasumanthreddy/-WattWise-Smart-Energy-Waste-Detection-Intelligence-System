from rest_framework import serializers, viewsets

from apps.audit.models import AuditLog
from apps.common.permissions import CanViewAuditLogs, OrgScopedQuerySetMixin


class AuditLogSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True, default=None)
    user_name = serializers.CharField(source="user.full_name", read_only=True, default=None)
    organization_name = serializers.CharField(source="organization.name", read_only=True, default=None)

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "user",
            "user_email",
            "user_name",
            "organization",
            "organization_name",
            "action",
            "entity_type",
            "entity_id",
            "details",
            "ip_address",
            "created_at",
        ]


class AuditLogViewSet(OrgScopedQuerySetMixin, viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related("user", "organization")
    serializer_class = AuditLogSerializer
    permission_classes = [CanViewAuditLogs]
    filterset_fields = ["action", "entity_type", "user", "organization"]
    search_fields = ["action", "entity_type", "entity_id", "user__email"]
    ordering_fields = ["created_at", "action"]
