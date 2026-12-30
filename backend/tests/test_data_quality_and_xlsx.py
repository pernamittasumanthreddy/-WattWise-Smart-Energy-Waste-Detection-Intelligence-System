import io
from datetime import datetime, timedelta, timezone

import pandas as pd
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.buildings.models import Building
from apps.energy.models import EnergyReading
from apps.energy.quality import compute_data_quality_score
from apps.organizations.models import Organization, OrganizationMembership


@pytest.mark.django_db
def test_data_quality_score_and_excel_import():
    org = Organization.objects.create(name="Quality Org", slug="quality-org")
    b = Building.objects.create(organization=org, name="Quality HQ", building_type="office")
    user = User.objects.create_user(
        email="qa@test.local", password="Password@123", role="energy_analyst", primary_organization=org
    )
    OrganizationMembership.objects.create(user=user, organization=org, role="energy_analyst")

    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    # Clean continuous hourly series with telemetry -> should earn grade A (100)
    EnergyReading.objects.bulk_create(
        [
            EnergyReading(
                building=b,
                timestamp=now + timedelta(hours=i),
                kwh=20.0 + (i % 3),
                voltage=230.0,
                current=90.0,
                power_factor=0.94,
                source="manual",
            )
            for i in range(10)
        ]
    )
    res_clean = compute_data_quality_score(EnergyReading.objects.filter(building=b))
    assert res_clean["total_readings"] == 10
    assert res_clean["quality_score"] == 100.0
    assert res_clean["grade"] == "A"
    assert res_clean["duplicate_rate_pct"] == 0.0

    # Inject duplicate, zero, and large gap -> score must drop
    EnergyReading.objects.create(building=b, timestamp=now, kwh=20.0, source="manual")
    EnergyReading.objects.create(building=b, timestamp=now + timedelta(hours=30), kwh=0.0, source="manual")
    res_degraded = compute_data_quality_score(EnergyReading.objects.filter(building=b))
    assert res_degraded["quality_score"] < res_clean["quality_score"]
    assert res_degraded["duplicate_rate_pct"] > 0
    assert res_degraded["negative_or_zero_count"] == 1
    assert res_degraded["large_gap_count"] == 1

    # Verify API endpoint
    client = APIClient()
    client.force_authenticate(user=user)
    api_resp = client.get(f"/api/v1/energy/readings/quality/?building={b.id}", HTTP_HOST="localhost")
    assert api_resp.status_code == 200
    assert api_resp.data["total_readings"] == 12

    # Verify Excel (.xlsx) import end-to-end
    df = pd.DataFrame(
        [
            {"timestamp": (now + timedelta(days=5, hours=1)).isoformat(), "kwh": 22.5, "voltage": 230.1},
            {"timestamp": (now + timedelta(days=5, hours=2)).isoformat(), "kwh": 24.0, "voltage": 229.9},
        ]
    )
    xbuf = io.BytesIO()
    with pd.ExcelWriter(xbuf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)
    xbuf.seek(0)
    xbuf.name = "readings.xlsx"
    imp_resp = client.post(
        "/api/v1/energy/imports/",
        {"file": xbuf, "building": b.id},
        format="multipart",
        HTTP_HOST="localhost",
    )
    assert imp_resp.status_code == 201
    assert imp_resp.data["imported_rows"] == 2
    assert imp_resp.data["file_type"] == "xlsx"
