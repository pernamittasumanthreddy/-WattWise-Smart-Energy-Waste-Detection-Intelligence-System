import io
from datetime import datetime, timedelta, timezone

import pandas as pd
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.anomalies.models import AnomalyDetection
from apps.buildings.models import Building, Floor, Zone
from apps.energy.models import EnergyReading
from apps.equipment.models import Equipment
from apps.organizations.models import Organization, OrganizationMembership
from apps.tariffs.models import EnergyTariff
from ml_engine.anomaly_detection import fit_and_detect_anomalies
from ml_engine.consumption_prediction import train_and_compare_regressors
from ml_engine.pipelines.synthetic_generator import generate_synthetic_readings
from ml_engine.preprocessing import clean_energy_dataframe, time_based_split
from ml_engine.recommendation_engine.engine import generate_recommendations_for_buildings


@pytest.fixture
def org_setup(db):
    org1 = Organization.objects.create(name="Alpha Estates", slug="alpha-estates")
    org2 = Organization.objects.create(name="Beta Towers", slug="beta-towers")
    tariff = EnergyTariff.objects.create(
        organization=org1,
        name="Tiered Test Tariff",
        base_rate_per_kwh=0.15,
        fixed_monthly_charge=50,
        slabs=[{"up_to_kwh": 100, "rate": 0.10}, {"up_to_kwh": None, "rate": 0.20}],
        is_default=True,
    )
    b1 = Building.objects.create(
        organization=org1,
        name="Alpha HQ",
        building_type="office",
        tariff=tariff,
        monthly_target_kwh=500,
    )
    b2 = Building.objects.create(
        organization=org2,
        name="Beta Secret Tower",
        building_type="commercial",
        monthly_target_kwh=500,
    )
    f1 = Floor.objects.create(building=b1, name="Floor 1", floor_number=1)
    z1 = Zone.objects.create(floor=f1, name="North Zone")
    eq1 = Equipment.objects.create(
        building=b1, floor=f1, zone=z1, name="Chiller 1", category="air_conditioner", rated_power_kw=10, expected_daily_hours=8
    )
    admin = User.objects.create_user(
        email="alpha_admin@test.local", password="Password@123", role="org_admin", primary_organization=org1
    )
    analyst = User.objects.create_user(
        email="alpha_analyst@test.local", password="Password@123", role="energy_analyst", primary_organization=org1
    )
    operator = User.objects.create_user(
        email="alpha_op@test.local", password="Password@123", role="building_operator", primary_organization=org1
    )
    for u in (admin, analyst, operator):
        OrganizationMembership.objects.create(user=u, organization=org1, role=u.role)

    return {"org1": org1, "org2": org2, "b1": b1, "b2": b2, "eq1": eq1, "tariff": tariff, "admin": admin, "analyst": analyst, "operator": operator}


def _auth_client(user):
    c = APIClient()
    c.force_authenticate(user=user)
    return c


def test_tariff_slab_calculation(org_setup):
    res = org_setup["tariff"].calculate_cost(250, include_fixed=True)
    # First 100 @ 0.10 = 10; next 150 @ 0.20 = 30; fixed = 50 => total 90
    assert res["energy_cost"] == 40.0
    assert res["total_cost"] == 90.0
    assert res["method"] == "tiered_slabs"


def test_auth_login_and_me(org_setup):
    client = APIClient()
    resp = client.post("/api/v1/auth/login/", {"email": "alpha_admin@test.local", "password": "Password@123"}, format="json")
    assert resp.status_code == 200
    assert "access" in resp.data
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")
    me = client.get("/api/v1/auth/me/")
    assert me.status_code == 200
    assert me.data["role"] == "org_admin"


def test_organization_data_isolation(org_setup):
    client = _auth_client(org_setup["admin"])
    resp = client.get("/api/v1/buildings/")
    assert resp.status_code == 200
    names = [b["name"] for b in resp.data["results"]]
    assert "Alpha HQ" in names
    assert "Beta Secret Tower" not in names


def test_operator_cannot_create_building_or_upload_csv(org_setup):
    client = _auth_client(org_setup["operator"])
    resp = client.post("/api/v1/buildings/", {"name": "Blocked Building", "building_type": "office"}, format="json")
    assert resp.status_code == 403
    csv_buf = io.BytesIO(b"timestamp,kwh\n2026-12-01T10:00:00Z,12.5\n")
    csv_buf.name = "test.csv"
    resp2 = client.post("/api/v1/energy/imports/", {"file": csv_buf, "building": org_setup["b1"].id}, format="multipart")
    assert resp2.status_code == 403


def test_csv_import_validation_and_duplicate_detection(org_setup):
    client = _auth_client(org_setup["analyst"])
    csv_content = (
        "timestamp,kwh,voltage,current\n"
        "2026-12-01T08:00:00Z,14.5,230,63\n"
        "2026-12-01T08:00:00Z,14.5,230,63\n"  # duplicate
        "bad-date,10.0,230,43\n"              # invalid timestamp
        "2026-12-01T09:00:00Z,-5.0,230,20\n"  # negative kwh
        "2026-12-01T10:00:00Z,21.2,230,92\n"
    ).encode("utf-8")
    f = io.BytesIO(csv_content)
    f.name = "readings.csv"
    resp = client.post("/api/v1/energy/imports/", {"file": f, "building": org_setup["b1"].id}, format="multipart")
    assert resp.status_code == 201
    assert resp.data["imported_rows"] == 2
    assert resp.data["duplicate_rows"] == 1
    assert resp.data["failed_rows"] == 2
    assert resp.data["status"] == "completed_with_errors"


def test_ml_preprocessing_and_time_split():
    now = datetime.now(timezone.utc)
    df = pd.DataFrame([
        {"timestamp": (now + timedelta(hours=i)).isoformat(), "kwh": float(10 + i), "building_id": 1}
        for i in range(20)
    ] + [{"timestamp": now.isoformat(), "kwh": 10.0, "building_id": 1}])
    cleaned = clean_energy_dataframe(df)
    assert len(cleaned) == 20
    tr, te = time_based_split(cleaned, train_ratio=0.8)
    assert tr["timestamp"].max() < te["timestamp"].min()


def test_isolation_forest_and_regression_models():
    df = generate_synthetic_readings("Test Office", "office", days=6, seed=7)
    df["id"] = range(1, len(df) + 1)
    df["building_id"] = 1
    res = fit_and_detect_anomalies(df, contamination=0.06)
    assert res["analyzed_rows"] > 100
    assert res["flagged_count"] >= 1
    assert "contributing_indicators" in res["anomalies"][0]

    reg = train_and_compare_regressors(df, "Test Office")
    assert not reg["fallback"]
    assert len(reg["models"]) == 3
    assert any(m["model_type"] == "linear_regression" for m in reg["models"])
    assert any(m["model_type"] == "random_forest" for m in reg["models"])
    assert any(m["model_type"] == "gradient_boosting" for m in reg["models"])
    assert "mae" in reg["best_metrics"] and "rmse" in reg["best_metrics"] and "r2" in reg["best_metrics"]


def test_recommendations_and_report_exports(org_setup):
    now = datetime.now(timezone.utc)
    EnergyReading.objects.bulk_create([
        EnergyReading(
            building=org_setup["b1"],
            equipment=org_setup["eq1"],
            timestamp=now - timedelta(hours=i),
            kwh=120.0,
            is_synthetic=True,
            source="synthetic",
        )
        for i in range(30)
    ])
    rec_res = generate_recommendations_for_buildings([org_setup["b1"]])
    assert rec_res["created_or_updated"] >= 1

    client = _auth_client(org_setup["analyst"])
    for fmt in ("csv", "xlsx", "pdf"):
        r = client.post("/api/v1/reports/generate/", {"report_type": "cost", "file_format": fmt, "title": f"Test {fmt}"}, format="json")
        assert r.status_code == 201
        dl = client.get(f"/api/v1/reports/{r.data['id']}/download/")
        assert dl.status_code == 200
        assert len(b"".join(dl.streaming_content)) > 50


def test_anomaly_review_workflow(org_setup):
    a = AnomalyDetection.objects.create(
        building=org_setup["b1"],
        detected_at=datetime.now(timezone.utc),
        observed_kwh=95.0,
        baseline_kwh=20.0,
        deviation_pct=375.0,
        anomaly_score=0.92,
        severity="critical",
        status="open",
        summary="Test critical spike",
        contributing_indicators=["High deviation"],
    )
    client = _auth_client(org_setup["analyst"])
    resp = client.post(f"/api/v1/anomalies/{a.id}/review/", {"decision": "false_positive", "notes": "Scheduled drill"}, format="json")
    assert resp.status_code == 200
    assert resp.data["status"] == "false_positive"
    assert resp.data["reviews"][0]["feedback_for_retraining"] is True
