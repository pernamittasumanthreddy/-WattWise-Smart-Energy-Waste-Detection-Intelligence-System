from django.db.models import Count
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.common.permissions import (
    ADMIN_ROLES,
    SUPER_ADMIN,
    get_user_organization_ids,
    is_super_admin,
    user_role,
)
from apps.common.utils import log_audit
from apps.organizations.models import Organization, OrganizationMembership
from apps.organizations.serializers import (
    OrganizationMembershipSerializer,
    OrganizationSerializer,
)
from rest_framework.exceptions import PermissionDenied


class OrganizationViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "industry", "contact_email"]
    ordering_fields = ["name", "created_at", "monthly_energy_target_kwh"]

    def get_queryset(self):
        qs = Organization.objects.annotate(
            building_count=Count("buildings", distinct=True),
            member_count=Count("memberships", distinct=True),
        )
        if is_super_admin(self.request.user):
            return qs
        return qs.filter(id__in=get_user_organization_ids(self.request.user))

    def perform_create(self, serializer):
        if not is_super_admin(self.request.user):
            raise PermissionDenied("Only Super Administrators can create organizations.")
        org = serializer.save()
        log_audit(self.request.user, "organization.created", "Organization", org.id, {"name": org.name}, org, self.request)

    def perform_update(self, serializer):
        if user_role(self.request.user) not in ADMIN_ROLES:
            raise PermissionDenied("Only Administrators can update organization settings.")
        org = serializer.save()
        log_audit(self.request.user, "organization.updated", "Organization", org.id, {"name": org.name}, org, self.request)

    def perform_destroy(self, instance):
        if not is_super_admin(self.request.user):
            raise PermissionDenied("Only Super Administrators can delete organizations.")
        log_audit(self.request.user, "organization.deleted", "Organization", instance.id, {"name": instance.name}, instance, self.request)
        instance.delete()


class OrganizationMembershipViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationMembershipSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["organization", "role", "is_active"]

    def get_queryset(self):
        qs = OrganizationMembership.objects.select_related("user", "organization")
        if is_super_admin(self.request.user):
            return qs
        return qs.filter(organization_id__in=get_user_organization_ids(self.request.user))

    def perform_create(self, serializer):
        if user_role(self.request.user) not in ADMIN_ROLES:
            raise PermissionDenied("Only Administrators can manage memberships.")
        m = serializer.save()
        log_audit(
            self.request.user,
            "membership.created",
            "OrganizationMembership",
            m.id,
            {"user": m.user.email, "role": m.role},
            m.organization,
            self.request,
        )

    def perform_update(self, serializer):
        if user_role(self.request.user) not in ADMIN_ROLES:
            raise PermissionDenied("Only Administrators can update memberships.")
        m = serializer.save()
        log_audit(
            self.request.user,
            "membership.updated",
            "OrganizationMembership",
            m.id,
            {"user": m.user.email, "role": m.role, "is_active": m.is_active},
            m.organization,
            self.request,
        )

    def perform_destroy(self, instance):
        if user_role(self.request.user) not in ADMIN_ROLES and user_role(self.request.user) != SUPER_ADMIN:
            raise PermissionDenied("Only Administrators can remove memberships.")
        instance.delete()
