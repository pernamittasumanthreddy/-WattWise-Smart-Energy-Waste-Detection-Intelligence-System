from rest_framework.permissions import BasePermission, SAFE_METHODS

SUPER_ADMIN = "super_admin"
ORG_ADMIN = "org_admin"
FACILITY_MANAGER = "facility_manager"
ENERGY_ANALYST = "energy_analyst"
BUILDING_OPERATOR = "building_operator"

ADMIN_ROLES = {SUPER_ADMIN, ORG_ADMIN}
MANAGER_ROLES = {SUPER_ADMIN, ORG_ADMIN, FACILITY_MANAGER}
ANALYST_ROLES = {SUPER_ADMIN, ORG_ADMIN, FACILITY_MANAGER, ENERGY_ANALYST}
AUDIT_ROLES = {SUPER_ADMIN, ORG_ADMIN, FACILITY_MANAGER}


def user_role(user):
    if not user or not user.is_authenticated:
        return None
    if getattr(user, "is_superuser", False):
        return SUPER_ADMIN
    return getattr(user, "role", BUILDING_OPERATOR)


def is_super_admin(user):
    return user_role(user) == SUPER_ADMIN


def get_user_organization_ids(user):
    if not user or not user.is_authenticated:
        return []
    from apps.organizations.models import OrganizationMembership

    ids = set(
        OrganizationMembership.objects.filter(user=user, is_active=True).values_list(
            "organization_id", flat=True
        )
    )
    if getattr(user, "primary_organization_id", None):
        ids.add(user.primary_organization_id)
    return list(ids)


class RolePermission(BasePermission):
    """Subclass or set `allowed_roles` on a view to restrict access."""

    allowed_roles = None

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        role = user_role(request.user)
        if role == SUPER_ADMIN:
            return True
        roles = getattr(view, "allowed_roles", self.allowed_roles)
        if roles is None:
            return True
        return role in roles


class ReadOnlyOrRoles(BasePermission):
    """Allow authenticated reads; require write_roles for unsafe methods."""

    write_roles = MANAGER_ROLES

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        role = user_role(request.user)
        if role == SUPER_ADMIN:
            return True
        roles = getattr(view, "write_roles", self.write_roles)
        return role in roles


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return is_super_admin(request.user)


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return user_role(request.user) in ADMIN_ROLES


class IsManagerOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return user_role(request.user) in MANAGER_ROLES


class IsAnalystOrAbove(BasePermission):
    def has_permission(self, request, view):
        return user_role(request.user) in ANALYST_ROLES


class CanViewAuditLogs(BasePermission):
    def has_permission(self, request, view):
        return user_role(request.user) in AUDIT_ROLES


class OrgScopedQuerySetMixin:
    """Filters queryset to user's organizations unless user is super_admin."""

    org_lookup = "organization_id"

    def filter_by_org(self, qs):
        user = self.request.user
        if not user or not user.is_authenticated:
            return qs.none()
        if is_super_admin(user):
            org_param = self.request.query_params.get("organization")
            if org_param:
                return qs.filter(**{self.org_lookup: org_param})
            return qs
        org_ids = get_user_organization_ids(user)
        if not org_ids:
            return qs.none()
        org_param = self.request.query_params.get("organization")
        if org_param and str(org_param) in {str(i) for i in org_ids}:
            return qs.filter(**{self.org_lookup: org_param})
        return qs.filter(**{f"{self.org_lookup}__in": org_ids})

    def get_queryset(self):
        return self.filter_by_org(super().get_queryset())
