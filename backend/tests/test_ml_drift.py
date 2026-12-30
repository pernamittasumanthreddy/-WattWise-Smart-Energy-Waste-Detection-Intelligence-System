from datetime import datetime, timedelta, timezone

import numpy as np
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.buildings.models import Building
from apps.energy.models import EnergyReading
from apps.organizations.models import Organization, OrganizationMembership
from ml_engine.evaluation.drift import detect_consumption_drift


def test_drift_stable_vs_shifted():
    rng = np.random.default_rng(123)
    ref = rng.normal(20.0, 2.0, size=100)
    stable_cur = rng.normal(20.2, 2.1, size=60)
    shifted_cur = rng.normal(32.0, 3.0, size=60)

    r_stable = detect_consumption_drift(ref, stable_cur)
    assert r_stable["status"] == "stable"
    assert r_stable["retrain_recommended"] is False

    r_shifted = detect_consumption_drift(ref, shifted_cur)
    assert r_shifted["status"] == "significant_drift"
    assert r_shifted["retrain_recommended"] is True
    assert r_shifted["mean_shift_pct"] > 40.0
    assert r_shifted["psi"] > 0.25


@pytest.mark.django_db
def test_drift_api_endpoint():
    org = Organization.objects.create(name="Drift Org", slug="drift-org")
    b = Building.objects.create(organization=org, name="Drift HQ", building_type="office")
    u = User.objects.create_user(
        email="drift@test.local", password="Password@123", role="energy_analyst", primary_organization=org
    )
    OrganizationMembership.objects.create(user=u, organization=org, role="energy_analyst")
    now = datetime.now(timezone.utc)
    readings = [
        EnergyReading(building=b, timestamp=now + timedelta(hours=i), kwh=20.0 if i < 40 else 38.0, source="manual")
        for i in range(60)
    ]
    EnergyReading.objects.bulk_create(readings)

    client = APIClient()
    client.force_authenticate(user=u)
    resp = client.get(f"/api/v1/predictions/drift/?building={b.id}", HTTP_HOST="localhost")
    assert resp.status_code == 200
    assert resp.data["status"] == "significant_drift"
    assert resp.data["retrain_recommended"] is True
