from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.organizations.views import OrganizationMembershipViewSet, OrganizationViewSet

router = DefaultRouter()
router.register("memberships", OrganizationMembershipViewSet, basename="membership")
router.register("", OrganizationViewSet, basename="organization")

urlpatterns = [path("", include(router.urls))]
