"""Seed WattWise with realistic development/demo data (clearly marked synthetic)."""
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.anomalies.models import AnomalyDetection
from apps.audit.models import AuditLog
from apps.buildings.models import Building, Floor, Room, Zone
from apps.energy.models import DatasetImport, EnergyReading
from apps.equipment.models import EnergyMeter, Equipment
from apps.maintenance.models import MaintenanceRecord, MaintenanceTask
from apps.notifications.models import Notification
from apps.organizations.models import Organization, OrganizationMembership
from apps.tariffs.models import EnergyTariff, UtilityBill
from ml_engine.pipelines.orchestrator import (
    run_anomaly_detection_pipeline,
    run_waste_detection_pipeline,
    train_and_forecast_pipeline,
)
from ml_engine.pipelines.synthetic_generator import generate_synthetic_readings
from ml_engine.recommendation_engine.engine import generate_recommendations_for_buildings


class Command(BaseCommand):
    help = "Seed database with demo organizations, users, buildings, synthetic readings, and trained ML outputs."

    def handle(self, *args, **options):
        self.stdout.write("Seeding WattWise...")

        org1, _ = Organization.objects.get_or_create(
            slug="verdant-estates",
            defaults={
                "name": "Verdant Estates Corp",
                "industry": "Commercial Real Estate",
                "address": "420 Greenway Boulevard, Austin, TX",
                "contact_email": "energy@verdant-estates.local",
                "monthly_energy_target_kwh": Decimal("45000"),
                "monthly_budget": Decimal("7500"),
                "reporting_period": "monthly",
                "currency": "USD",
            },
        )
        org2, _ = Organization.objects.get_or_create(
            slug="meridian-campus",
            defaults={
                "name": "Meridian Campus Group",
                "industry": "Higher Education",
                "address": "88 Oakridge Ave, Portland, OR",
                "contact_email": "facilities@meridian.local",
                "monthly_energy_target_kwh": Decimal("28000"),
                "monthly_budget": Decimal("4200"),
                "reporting_period": "quarterly",
                "currency": "USD",
            },
        )

        # Users covering all 5 roles
        users_spec = [
            ("admin@wattwise.local", "Elena", "Vance", "super_admin", "Chief Energy Architect", org1, True),
            ("orgadmin@wattwise.local", "Marcus", "Hale", "org_admin", "VP of Sustainability", org1, False),
            ("manager@wattwise.local", "Priya", "Nair", "facility_manager", "Senior Facility Manager", org1, False),
            ("analyst@wattwise.local", "Daniel", "Okafor", "energy_analyst", "Lead Energy Data Analyst", org1, False),
            ("operator@wattwise.local", "Liam", "Chen", "building_operator", "HVAC & Electrical Technician", org1, False),
            ("meridian@wattwise.local", "Sofia", "Reyes", "org_admin", "Campus Energy Director", org2, False),
        ]
        user_objs = {}
        for email, fn, ln, role, title, org, is_super in users_spec:
            u, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": fn,
                    "last_name": ln,
                    "role": role,
                    "job_title": title,
                    "primary_organization": org,
                    "is_staff": is_super,
                    "is_superuser": is_super,
                },
            )
            if created:
                u.set_password("WattWise@123")
                u.save()
            OrganizationMembership.objects.get_or_create(
                user=u, organization=org, defaults={"role": role}
            )
            user_objs[role if org == org1 else "meridian_admin"] = u

        # Tariffs (with tiered slabs)
        slab_tariff, _ = EnergyTariff.objects.get_or_create(
            organization=org1,
            name="Commercial Tiered Time-of-Use",
            defaults={
                "currency": "USD",
                "base_rate_per_kwh": Decimal("0.1450"),
                "peak_rate_per_kwh": Decimal("0.2150"),
                "off_peak_rate_per_kwh": Decimal("0.0950"),
                "peak_start_hour": 9,
                "peak_end_hour": 20,
                "demand_charge_per_kw": Decimal("12.50"),
                "fixed_monthly_charge": Decimal("180.00"),
                "slabs": [
                    {"up_to_kwh": 5000, "rate": 0.125},
                    {"up_to_kwh": 15000, "rate": 0.155},
                    {"up_to_kwh": None, "rate": 0.195},
                ],
                "is_default": True,
            },
        )
        flat_tariff, _ = EnergyTariff.objects.get_or_create(
            organization=org1,
            name="Standard Fixed Commercial",
            defaults={
                "currency": "USD",
                "base_rate_per_kwh": Decimal("0.1600"),
                "fixed_monthly_charge": Decimal("95.00"),
                "slabs": [],
                "is_default": False,
            },
        )
        EnergyTariff.objects.get_or_create(
            organization=org2,
            name="Campus Education Tariff",
            defaults={
                "currency": "USD",
                "base_rate_per_kwh": Decimal("0.1280"),
                "fixed_monthly_charge": Decimal("120.00"),
                "is_default": True,
            },
        )

        # Buildings
        b_specs = [
            {
                "name": "EcoTower HQ",
                "code": "WW-HQ-01",
                "city": "Austin",
                "address": "420 Greenway Boulevard",
                "building_type": "office",
                "area_sqm": 6200,
                "num_floors": 3,
                "operating_start_hour": 8,
                "operating_end_hour": 19,
                "operates_weekends": False,
                "tariff": slab_tariff,
                "monthly_target_kwh": 18000,
                "floors": [
                    ("Ground Lobby", 1, 1800, [("Main Atrium", "Lobby", 420), ("Core Mechanical", "Plant", 240)]),
                    ("Floor 2 - Studios", 2, 2200, [("Workspace North", "Office", 880), ("Workspace South", "Office", 840)]),
                    ("Floor 3 - Executive", 3, 2200, [("Boardroom Wing", "Conference", 600), ("Data Closet", "IT", 160)]),
                ],
                "equipment": [
                    ("Main HVAC Chiller", "air_conditioner", "Ground Lobby", "Core Mechanical", 18.5, 11),
                    ("Atrium LED Lighting", "lighting", "Ground Lobby", "Main Atrium", 4.2, 12),
                    ("North Floor AHU Fan", "fan", "Floor 2 - Studios", "Workspace North", 6.5, 11),
                    ("Workstations & Displays", "computer", "Floor 2 - Studios", "Workspace South", 8.8, 10),
                    ("Passenger Elevator Bank", "elevator", "Ground Lobby", "Main Atrium", 11.0, 9),
                ],
                "seed": 101,
            },
            {
                "name": "GreenLab Innovation Center",
                "code": "WW-LAB-02",
                "city": "Austin",
                "address": "455 Solar Terrace",
                "building_type": "commercial",
                "area_sqm": 4800,
                "num_floors": 2,
                "operating_start_hour": 7,
                "operating_end_hour": 20,
                "operates_weekends": False,
                "tariff": slab_tariff,
                "monthly_target_kwh": 14500,
                "floors": [
                    ("Lab Floor 1", 1, 2500, [("Testing Bay A", "Lab", 900), ("Cold Storage Zone", "Storage", 360)]),
                    ("Lab Floor 2", 2, 2300, [("Analytics Studio", "Office", 780), ("Mechanical Room", "Plant", 280)]),
                ],
                "equipment": [
                    ("Lab HVAC Rooftop Unit", "air_conditioner", "Lab Floor 2", "Mechanical Room", 15.0, 13),
                    ("Cold Storage Refrigerator", "refrigerator", "Lab Floor 1", "Cold Storage Zone", 5.5, 24),
                    ("Circulation Water Pump", "pump", "Lab Floor 1", "Testing Bay A", 7.2, 12),
                    ("Bench Test Motor Drive", "industrial_motor", "Lab Floor 1", "Testing Bay A", 12.0, 9),
                ],
                "seed": 202,
            },
            {
                "name": "Harborview Clinic Wing",
                "code": "WW-CLI-03",
                "city": "Houston",
                "address": "112 Coastal Park Way",
                "building_type": "hospital",
                "area_sqm": 3900,
                "num_floors": 2,
                "operating_start_hour": 6,
                "operating_end_hour": 22,
                "operates_weekends": True,
                "tariff": flat_tariff,
                "monthly_target_kwh": 21000,
                "floors": [
                    ("Clinic Level 1", 1, 2000, [("Patient Care East", "Medical", 950), ("Imaging Suite", "Medical", 450)]),
                    ("Clinic Level 2", 2, 1900, [("Admin & Records", "Office", 700), ("HVAC Penthouse", "Plant", 320)]),
                ],
                "equipment": [
                    ("Medical Chiller Unit", "air_conditioner", "Clinic Level 2", "HVAC Penthouse", 24.0, 20),
                    ("Corridor Smart Lighting", "lighting", "Clinic Level 1", "Patient Care East", 5.0, 18),
                    ("Booster Supply Pump", "pump", "Clinic Level 2", "HVAC Penthouse", 6.0, 16),
                ],
                "seed": 303,
            },
        ]

        buildings = []
        sample_csv_frames = []

        for spec in b_specs:
            b, _ = Building.objects.get_or_create(
                organization=org1,
                name=spec["name"],
                defaults={
                    "code": spec["code"],
                    "city": spec["city"],
                    "address": spec["address"],
                    "building_type": spec["building_type"],
                    "category": "Smart Certified",
                    "area_sqm": Decimal(str(spec["area_sqm"])),
                    "num_floors": spec["num_floors"],
                    "operating_start_hour": spec["operating_start_hour"],
                    "operating_end_hour": spec["operating_end_hour"],
                    "operates_weekends": spec["operates_weekends"],
                    "tariff": spec["tariff"],
                    "monthly_target_kwh": Decimal(str(spec["monthly_target_kwh"])),
                },
            )
            buildings.append(b)

            floor_map = {}
            zone_map = {}
            for fname, fnum, farea, zones in spec["floors"]:
                fl, _ = Floor.objects.get_or_create(
                    building=b,
                    floor_number=fnum,
                    defaults={"name": fname, "area_sqm": Decimal(str(farea))},
                )
                floor_map[fname] = fl
                for zname, ztype, zarea in zones:
                    zn, _ = Zone.objects.get_or_create(
                        floor=fl,
                        name=zname,
                        defaults={"zone_type": ztype, "area_sqm": Decimal(str(zarea))},
                    )
                    zone_map[zname] = zn
                    Room.objects.get_or_create(zone=zn, name=f"{zname} Main Room", defaults={"room_number": f"{fnum}01"})

            EnergyMeter.objects.get_or_create(
                meter_id=f"MTR-{spec['code']}",
                defaults={"building": b, "name": f"{b.name} Main Meter", "meter_type": "smart_main"},
            )

            eq_specs_for_gen = []
            eq_map = {}
            for ename, ecat, efname, ezname, rated_kw, hrs in spec["equipment"]:
                eq, _ = Equipment.objects.get_or_create(
                    building=b,
                    name=ename,
                    defaults={
                        "floor": floor_map[efname],
                        "zone": zone_map[ezname],
                        "category": ecat,
                        "asset_tag": f"{spec['code']}-{ecat[:3].upper()}",
                        "rated_power_kw": Decimal(str(rated_kw)),
                        "expected_daily_hours": Decimal(str(hrs)),
                        "expected_monthly_kwh": Decimal(str(round(rated_kw * hrs * 30, 2))),
                        "status": "active",
                    },
                )
                eq_map[ename] = eq
                eq_specs_for_gen.append(
                    {"name": ename, "floor": efname, "zone": ezname, "rated_kw": rated_kw}
                )

            # Seed synthetic readings only if building has none yet
            if not EnergyReading.objects.filter(building=b).exists():
                df = generate_synthetic_readings(
                    building_name=b.name,
                    building_type=b.building_type,
                    days=18,
                    operating_start=b.operating_start_hour,
                    operating_end=b.operating_end_hour,
                    operates_weekends=b.operates_weekends,
                    equipment_specs=eq_specs_for_gen,
                    seed=spec["seed"],
                )
                sample_csv_frames.append(df.head(120))
                imp = DatasetImport.objects.create(
                    organization=org1,
                    building=b,
                    uploaded_by=user_objs["energy_analyst"],
                    file_name=f"synthetic_{spec['code'].lower()}_18d.csv",
                    file_type="csv",
                    status="completed",
                    total_rows=len(df),
                    imported_rows=len(df),
                    is_synthetic=True,
                    notes="Development synthetic dataset generated by seed_wattwise.",
                )
                objs = []
                for row in df.to_dict(orient="records"):
                    eq = eq_map.get(row["equipment"])
                    objs.append(
                        EnergyReading(
                            building=b,
                            floor=eq.floor if eq else None,
                            zone=eq.zone if eq else None,
                            equipment=eq,
                            dataset_import=imp,
                            timestamp=row["timestamp"],
                            kwh=row["kwh"],
                            voltage=row["voltage"],
                            current=row["current"],
                            power_kw=row["power_kw"],
                            power_factor=row["power_factor"],
                            operating_state=row["operating_state"],
                            source="synthetic",
                            is_synthetic=True,
                        )
                    )
                EnergyReading.objects.bulk_create(objs, batch_size=1000)
                self.stdout.write(f"  Created {len(objs)} synthetic readings for {b.name}")

            # Utility bill for cost comparison
            today = date.today()
            p_start = today.replace(day=1) - timedelta(days=30)
            p_end = today.replace(day=1) - timedelta(days=1)
            total_kwh = sum(EnergyReading.objects.filter(building=b).values_list("kwh", flat=True))
            est = b.tariff.calculate_cost(total_kwh, include_fixed=True)["total_cost"] if b.tariff else total_kwh * 0.15
            UtilityBill.objects.get_or_create(
                building=b,
                billing_period_start=p_start,
                billing_period_end=p_end,
                defaults={
                    "organization": org1,
                    "tariff": b.tariff,
                    "recorded_kwh": Decimal(str(round(total_kwh, 2))),
                    "estimated_amount": Decimal(str(round(est, 2))),
                    "recorded_amount": Decimal(str(round(est * 1.07, 2))),
                    "notes": "Sample synthetic utility invoice for bill variance demonstration.",
                },
            )

        # Save sample CSV to datasets/sample for easy user testing
        if sample_csv_frames:
            sample_dir = Path(__file__).resolve().parent.parent.parent.parent.parent.parent / "datasets" / "sample"
            sample_dir.mkdir(parents=True, exist_ok=True)
            out_csv = sample_dir / "sample_energy_synthetic.csv"
            sample_csv_frames[0].to_csv(out_csv, index=False)

        # Run real ML pipelines
        if not AnomalyDetection.objects.exists():
            self.stdout.write("  Running Isolation Forest anomaly detection...")
            run_anomaly_detection_pipeline(buildings, contamination=0.055, user=user_objs["energy_analyst"])
            run_waste_detection_pipeline(buildings)

        self.stdout.write("  Training regression prediction models (LR / RF / GBR)...")
        train_and_forecast_pipeline(buildings, user=user_objs["energy_analyst"])

        self.stdout.write("  Generating data-driven recommendations...")
        generate_recommendations_for_buildings(buildings)

        # Seed maintenance task & record linked to first anomaly
        first_anom = AnomalyDetection.objects.first()
        if first_anom and not MaintenanceTask.objects.exists():
            task = MaintenanceTask.objects.create(
                building=first_anom.building,
                equipment=first_anom.equipment,
                anomaly=first_anom,
                title=f"Inspect unusual load on {first_anom.equipment.name if first_anom.equipment else first_anom.building.name}",
                description=f"Triggered by Isolation Forest alert ({first_anom.summary}). Verify damper schedules, coils, and power draw.",
                assigned_to=user_objs["building_operator"],
                created_by=user_objs["facility_manager"],
                priority="high",
                status="in_progress",
                due_date=date.today() + timedelta(days=3),
                estimated_cost=Decimal("240.00"),
            )
            MaintenanceRecord.objects.create(
                task=task,
                building=first_anom.building,
                equipment=first_anom.equipment,
                performed_by=user_objs["building_operator"],
                service_date=date.today(),
                issue_summary="Initial electrical draw inspection completed",
                action_taken="Verified breaker loading and logged setpoint schedule; follow-up calibration pending.",
                cost=Decimal("85.00"),
            )
            MaintenanceTask.objects.create(
                building=buildings[1],
                title="Quarterly condenser coil cleaning — Lab Rooftop Unit",
                description="Scheduled preventive maintenance to improve COP efficiency.",
                assigned_to=user_objs["building_operator"],
                created_by=user_objs["facility_manager"],
                priority="medium",
                status="pending",
                due_date=date.today() + timedelta(days=7),
                estimated_cost=Decimal("320.00"),
            )

        # Notifications
        if not Notification.objects.exists():
            for u in [user_objs["super_admin"], user_objs["org_admin"], user_objs["facility_manager"], user_objs["energy_analyst"]]:
                Notification.objects.create(
                    user=u,
                    organization=org1,
                    title="Synthetic demo dataset loaded",
                    message="Three buildings seeded with 18 days of clearly marked synthetic hourly readings, Isolation Forest anomalies, and regression forecasts.",
                    category="system",
                    severity="info",
                    link="/dashboard",
                )
                Notification.objects.create(
                    user=u,
                    organization=org1,
                    title="High overnight consumption flagged in EcoTower HQ",
                    message="Off-hours baseline exceeded scheduled load. Review waste findings and anomaly diagnostic indicators.",
                    category="overnight_usage",
                    severity="warning",
                    link="/anomalies",
                )

        AuditLog.objects.get_or_create(
            action="system.seeded",
            entity_type="Organization",
            entity_id=str(org1.id),
            defaults={
                "user": user_objs["super_admin"],
                "organization": org1,
                "details": {"buildings": len(buildings), "synthetic": True, "at": timezone.now().isoformat()},
            },
        )

        # Add a building to org2 so tenant isolation can be tested cleanly
        Building.objects.get_or_create(
            organization=org2,
            name="Meridian Science Hall",
            defaults={
                "code": "MER-01",
                "city": "Portland",
                "building_type": "educational",
                "area_sqm": Decimal("5100"),
                "num_floors": 3,
                "monthly_target_kwh": Decimal("19000"),
            },
        )

        self.stdout.write(self.style.SUCCESS("WattWise seeding complete!"))
