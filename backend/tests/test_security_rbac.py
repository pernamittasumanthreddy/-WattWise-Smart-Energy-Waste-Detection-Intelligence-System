import io

import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.buildings.models import Building
from apps.organizations.models import Organization, OrganizationMembership


@pytest.mark.django_db
def test_unauthenticated_requests_rejected():
    client = APIClient()
    for path in (
        "/api/v1/buildings/",
        "/api/v1/analytics/dashboard/",
        "/api/v1/anomalies/",
        "/api/v1/audit/",
    ):
        resp = client.get(path, HTTP_HOST="localhost")
        assert resp.status_code == 401


@pytest.mark.django_db
def test_public_registration_cannot_escalate_to_super_admin():
    client = APIClient()
    resp = client.post(
        "/api/v1/auth/register/",
        {
            "email": "attacker@example.com",
            "first_name": "Test",
            "last_name": "User",
            "password": "StrongPassword!99",
            "password_confirm": "StrongPassword!99",
            "role": "super_admin",
            "organization_name": "New Org",
        },
        format="json",
        HTTP_HOST="localhost",
    )
    assert resp.status_code == 201
    assert resp.data["user"]["role"] != "super_admin"


@pytest.mark.django_db
def test_audit_log_restricted_and_cross_org_object_hidden():
    org_a = Organization.objects.create(name="Org A", slug="org-a")
    org_b = Organization.objects.create(name="Org B", slug="org-b")
    secret_b = Building.objects.create(organization=org_b, name="Org B Private", building_type="office")
    analyst = User.objects.create_user(
        email="analyst_a@test.local", password="Password@123", role="energy_analyst", primary_organization=org_a
    )
    OrganizationMembership.objects.create(user=analyst, organization=org_a, role="energy_analyst")

    client = APIClient()
    client.force_authenticate(user=analyst)

    # Energy analyst cannot view audit logs
    assert client.get("/api/v1/audit/", HTTP_HOST="localhost").status_code == 403

    # Direct access to another org's building ID is denied (404 via org-scoped queryset)
    assert client.get(f"/api/v1/buildings/{secret_b.id}/", HTTP_HOST="localhost").status_code == 404

    # Invalid upload extension rejected
    bad_file = io.BytesIO(b"not a csv")
    bad_file.name = "malicious.exe"
    resp = client.post("/api/v1/energy/imports/", {"file": bad_file}, format="multipart", HTTP_HOST="localhost")
    assert resp.status_code == 400
