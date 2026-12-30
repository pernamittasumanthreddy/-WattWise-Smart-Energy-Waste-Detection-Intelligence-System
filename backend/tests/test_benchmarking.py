import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.buildings.benchmarking import compute_building_benchmarks
from apps.buildings.models import Building
from apps.energy.models import EnergyReading
from apps.organizations.models import Organization, OrganizationMembership
from datetime import datetime, timezone


@pytest.mark.django_db
def test_eui_benchmark_known_values_and_ranking():
    org = Organization.objects.create(name="Bench Org", slug="bench-org")
    b_eff = Building.objects.create(
        organization=org, name="Efficient Office", building_type="office", area_sqm=1000, monthly_target_kwh=12000
    )
    b_heavy = Building.objects.create(
        organization=org, name="Heavy Office", building_type="office", area_sqm=1000, monthly_target_kwh=12000
    )
    now = datetime.now(timezone.utc)
    # 10,000 kWh / 1,000 m² = 10.0 kWh/m² (vs ref 15.0 => <= 12.75 => excellent)
    EnergyReading.objects.create(building=b_eff, timestamp=now, kwh=10000.0, source="manual")
    # 20,000 kWh / 1,000 m² = 20.0 kWh/m² (vs ref 15.0 => +33.3% => needs_attention)
    EnergyReading.objects.create(building=b_heavy, timestamp=now, kwh=20000.0, source="manual")

    res = compute_building_benchmarks([b_eff, b_heavy])
    assert res["building_count"] == 2
    assert res["average_eui_kwh_per_sqm"] == 15.0
    first, second = res["benchmarks"]
    assert first["building_name"] == "Efficient Office"
    assert first["eui_kwh_per_sqm"] == 10.0
    assert first["rating"] == "excellent"
    assert first["rank"] == 1
    assert first["efficiency_percentile"] == 100.0
    assert second["building_name"] == "Heavy Office"
    assert second["eui_kwh_per_sqm"] == 20.0
    assert second["rating"] == "needs_attention"
    assert second["variance_vs_reference_pct"] == 33.3

    user = User.objects.create_user(
        email="bench@test.local", password="Password@123", role="energy_analyst", primary_organization=org
    )
    OrganizationMembership.objects.create(user=user, organization=org, role="energy_analyst")
    client = APIClient()
    client.force_authenticate(user=user)
    resp = client.get("/api/v1/buildings/benchmarks/", HTTP_HOST="localhost")
    assert resp.status_code == 200
    assert resp.data["building_count"] == 2
