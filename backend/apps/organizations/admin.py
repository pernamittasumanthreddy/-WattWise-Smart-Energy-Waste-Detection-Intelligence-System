from django.contrib import admin
from apps.organizations.models import Organization, OrganizationMembership

admin.site.register(Organization)
admin.site.register(OrganizationMembership)
