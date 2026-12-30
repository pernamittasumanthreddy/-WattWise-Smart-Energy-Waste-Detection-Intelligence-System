from collections import defaultdict
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
from django.db.models import Avg, Sum

from apps.anomalies.models import AnomalyDetection, WasteFinding
from apps.energy.models import EnergyReading
from apps.equipment.models import Equipment
from apps.predictions.models import MLModelVersion, Prediction
from apps.tariffs.models import EnergyTariff
from ml_engine.anomaly_detection import fit_and_detect_anomalies
from ml_engine.consumption_prediction import train_and_compare_regressors


def _get_rate(building) -> float:
    if building.tariff:
        return float(building.tariff.base_rate_per_kwh)
    t = EnergyTariff.objects.filter(organization=building.organization, is_default=True).first()
    return float(t.base_rate_per_kwh) if t else 0.15


def run_anomaly_detection_pipeline(buildings: list, contamination: float = 0.06, user=None) -> dict:
    b_ids = [b.id for b in buildings]
    qs = (
        EnergyReading.objects.filter(building_id__in=b_ids)
        .select_related("building", "equipment")
        .order_by("timestamp")
    )
    rows = []
    for r in qs:
        rows.append(
            {
                "id": r.id,
                "building_id": r.building_id,
                "floor_id": r.floor_id,
                "zone_id": r.zone_id,
                "equipment_id": r.equipment_id,
                "equipment_category": r.equipment.category if r.equipment else "other",
                "operating_start_hour": r.building.operating_start_hour,
                "operating_end_hour": r.building.operating_end_hour,
                "operates_weekends": r.building.operates_weekends,
                "timestamp": r.timestamp,
                "kwh": r.kwh,
                "is_synthetic": r.is_synthetic,
            }
        )
    df = pd.DataFrame(rows)
    res = fit_and_detect_anomalies(df, contamination=contamination)
    if not res["version"]:
        return {
            "analyzed_rows": res["analyzed_rows"],
            "created_count": 0,
            "model_version": None,
            "note": res["metrics"].get("note", ""),
        }

    org = buildings[0].organization
    MLModelVersion.objects.filter(organization=org, task="anomaly_detection").update(is_active=False)
    model_ver = MLModelVersion.objects.create(
        organization=org,
        name="Isolation Forest Anomaly Detector",
        task="anomaly_detection",
        model_type="isolation_forest",
        version=res["version"],
        artifact_path=res["artifact_path"],
        metrics=res["metrics"],
        hyperparameters=res.get("hyperparameters", {}),
        feature_columns=res["feature_columns"],
        training_rows=res["analyzed_rows"],
        dataset_summary=f"Trained on {res['analyzed_rows']} readings across {len(buildings)} building(s).",
        is_active=True,
        trained_by=user,
    )

    # Avoid duplicating existing anomaly rows for the exact same reading_id
    existing_reading_ids = set(
        AnomalyDetection.objects.filter(building_id__in=b_ids, reading_id__isnull=False).values_list(
            "reading_id", flat=True
        )
    )
    objs = []
    for a in res["anomalies"]:
        rid = a.pop("reading_id")
        if rid and rid in existing_reading_ids:
            continue
        objs.append(AnomalyDetection(reading_id=rid, model_version=model_ver, **a))

    if objs:
        AnomalyDetection.objects.bulk_create(objs, batch_size=500)

    return {
        "model_version_id": model_ver.id,
        "model_version": model_ver.version,
        "analyzed_rows": res["analyzed_rows"],
        "flagged_count": res["flagged_count"],
        "created_count": len(objs),
        "metrics": res["metrics"],
    }


def run_waste_detection_pipeline(buildings: list) -> dict:
    """Identify possible & confirmed energy waste patterns from recorded consumption."""
    created_count = 0

    for building in buildings:
        rate = _get_rate(building)
        readings = list(
            EnergyReading.objects.filter(building=building).order_by("timestamp")
        )
        if len(readings) < 6:
            continue

        is_synth = any(r.is_synthetic for r in readings)
        vals = [r.kwh for r in readings]
        mean_kwh = float(np.mean(vals))
        std_kwh = float(np.std(vals))

        # 1. Outside operating hours & overnight high consumption
        op_vals = [
            r.kwh
            for r in readings
            if building.operating_start_hour <= r.timestamp.hour < building.operating_end_hour
            and (building.operates_weekends or r.timestamp.weekday() < 5)
        ]
        op_avg = float(np.mean(op_vals)) if op_vals else mean_kwh
        expected_off = max(0.2, op_avg * 0.35)

        off_by_date = defaultdict(list)
        overnight_by_date = defaultdict(list)
        weekend_by_date = defaultdict(list)

        for r in readings:
            h = r.timestamp.hour
            is_wknd = r.timestamp.weekday() >= 5
            if not (building.operating_start_hour <= h < building.operating_end_hour):
                off_by_date[r.timestamp.date()].append(r)
            if h >= 22 or h <= 5:
                overnight_by_date[r.timestamp.date()].append(r)
            if is_wknd and not building.operates_weekends:
                weekend_by_date[r.timestamp.date()].append(r)

        def _record_waste(pattern_type, det_date, obs, exp, severity, classification, investigation, evidence, equipment=None, zone=None, floor=None):
            nonlocal created_count
            excess = max(0.0, obs - exp)
            if excess <= 0.5:
                return
            WasteFinding.objects.update_or_create(
                building=building,
                pattern_type=pattern_type,
                detected_date=det_date,
                equipment=equipment,
                defaults={
                    "floor": floor,
                    "zone": zone,
                    "classification": classification,
                    "observed_kwh": round(obs, 2),
                    "expected_baseline_kwh": round(exp, 2),
                    "estimated_excess_kwh": round(excess, 2),
                    "estimated_excess_cost": round(excess * rate, 2),
                    "severity": severity,
                    "suggested_investigation": investigation,
                    "evidence_summary": evidence,
                    "is_synthetic": is_synth,
                },
            )
            created_count += 1

        # Top off-hours dates
        off_excess_dates = []
        for d, grp in off_by_date.items():
            obs = sum(r.kwh for r in grp)
            exp = expected_off * len(grp)
            if obs > exp * 1.45:
                off_excess_dates.append((obs - exp, d, obs, exp))
        off_excess_dates.sort(reverse=True)
        for exc, d, obs, exp in off_excess_dates[:5]:
            _record_waste(
                "outside_operating_hours",
                d,
                obs,
                exp,
                "high" if exc > exp else "medium",
                "possible_waste",
                "Verify HVAC, chillers, and lighting shutoff schedules after closing hours.",
                f"Observed {obs:.1f} kWh outside {building.operating_start_hour:02d}:00-{building.operating_end_hour:02d}:00 vs {exp:.1f} kWh expected.",
            )

        # Overnight high consumption
        for d, grp in sorted(overnight_by_date.items(), reverse=True)[:10]:
            obs = sum(r.kwh for r in grp)
            exp = max(0.2, op_avg * 0.25) * len(grp)
            if obs > exp * 1.6:
                _record_waste(
                    "overnight_high_usage",
                    d,
                    obs,
                    exp,
                    "high" if obs > exp * 2.2 else "medium",
                    "possible_waste",
                    "Check overnight base load, security/lobby lighting, and unattended equipment.",
                    f"Overnight readings totaled {obs:.1f} kWh against expected {exp:.1f} kWh.",
                )

        # Unusual weekend usage
        for d, grp in weekend_by_date.items():
            obs = sum(r.kwh for r in grp)
            exp = expected_off * len(grp)
            if obs > exp * 1.55:
                _record_waste(
                    "weekend_unusual",
                    d,
                    obs,
                    exp,
                    "medium",
                    "possible_waste",
                    "Confirm whether weekend occupancy occurred or set automated weekend setback.",
                    f"Weekend usage reached {obs:.1f} kWh while building schedule excludes weekends.",
                )

        # Sudden consumption spikes (> mean + 2.5 std)
        spike_threshold = mean_kwh + 2.5 * max(std_kwh, 1.0)
        spikes = [r for r in readings if r.kwh > spike_threshold]
        for r in sorted(spikes, key=lambda x: x.kwh, reverse=True)[:4]:
            _record_waste(
                "sudden_spike",
                r.timestamp.date(),
                r.kwh,
                mean_kwh,
                "critical" if r.kwh > spike_threshold * 1.3 else "high",
                "possible_waste",
                "Inspect concurrent high-load equipment startups and power quality logs.",
                f"Single reading of {r.kwh:.1f} kWh exceeded spike threshold {spike_threshold:.1f} kWh.",
                equipment=r.equipment,
                zone=r.zone,
                floor=r.floor,
            )

        # Idle equipment consumption (only when explicit operating_state=='idle' is supplied!)
        idle_reads = [r for r in readings if (r.operating_state or "").lower() == "idle" and r.kwh > 1.5]
        if idle_reads:
            obs = sum(r.kwh for r in idle_reads)
            exp = 0.2 * len(idle_reads)
            _record_waste(
                "idle_equipment",
                idle_reads[-1].timestamp.date(),
                obs,
                exp,
                "high",
                "confirmed_waste",
                "Investigate why equipment reported 'idle' state while drawing significant power.",
                f"{len(idle_reads)} readings reported operating_state='idle' while consuming {obs:.1f} kWh.",
                equipment=idle_reads[-1].equipment,
            )

        # Persistent above building target
        total_kwh = sum(vals)
        target = float(building.monthly_target_kwh or 0)
        if target > 0 and total_kwh > target * 1.1:
            _record_waste(
                "above_target",
                readings[-1].timestamp.date(),
                total_kwh,
                target,
                "high",
                "confirmed_waste",
                "Audit highest-consuming floors/zones and adjust building load management plan.",
                f"Cumulative recorded load ({total_kwh:.1f} kWh) exceeds monthly target ({target:.1f} kWh).",
            )

        # Equipment consuming above expected
        for eq in Equipment.objects.filter(building=building):
            eq_total = float(EnergyReading.objects.filter(equipment=eq).aggregate(t=Sum("kwh"))["t"] or 0.0)
            exp = float(eq.expected_monthly_kwh or 0)
            if exp > 0 and eq_total > exp * 1.25:
                _record_waste(
                    "equipment_overconsumption",
                    readings[-1].timestamp.date(),
                    eq_total,
                    exp,
                    "high" if eq_total > exp * 1.5 else "medium",
                    "possible_waste",
                    f"Inspect {eq.name} for maintenance issues, fouling, or extended duty cycles.",
                    f"Recorded {eq_total:.1f} kWh vs expected {exp:.1f} kWh nameplate estimate.",
                    equipment=eq,
                    zone=eq.zone,
                    floor=eq.floor,
                )

    return {"created_count": created_count, "buildings_scanned": len(buildings)}


def train_and_forecast_pipeline(buildings: list, user=None) -> dict:
    total_preds = 0
    best_model_id = None
    best_model_type = None
    summary_models = []

    for building in buildings:
        rate = _get_rate(building)
        qs = EnergyReading.objects.filter(building=building).order_by("timestamp")
        rows = [
            {
                "timestamp": r.timestamp,
                "kwh": r.kwh,
                "building_type": building.building_type,
                "operating_start_hour": building.operating_start_hour,
                "operating_end_hour": building.operating_end_hour,
                "is_synthetic": r.is_synthetic,
            }
            for r in qs
        ]
        if not rows:
            continue
        df = pd.DataFrame(rows)
        res = train_and_compare_regressors(df, building_name=building.name)

        if res.get("fallback"):
            summary_models.append({"building": building.name, "fallback": True, "note": res["note"]})
            Prediction.objects.filter(building=building).delete()
            Prediction.objects.bulk_create(
                [
                    Prediction(
                        building=building,
                        horizon=f["horizon"],
                        target_timestamp=f["target_timestamp"],
                        predicted_kwh=f["predicted_kwh"],
                        lower_bound_kwh=f.get("lower_bound_kwh"),
                        upper_bound_kwh=f.get("upper_bound_kwh"),
                        estimated_cost=round(f["predicted_kwh"] * rate, 2),
                    )
                    for f in res["forecasts"]
                ]
            )
            total_preds += len(res["forecasts"])
            continue

        best_ver_obj = None
        for m in res["models"]:
            is_best = m["model_type"] == res["best_model_type"]
            mv = MLModelVersion.objects.create(
                organization=building.organization,
                name=m["name"],
                task="consumption_prediction",
                model_type=m["model_type"],
                version=m["version"],
                artifact_path=m["artifact_path"],
                metrics=m["metrics"],
                feature_columns=m["feature_columns"],
                training_rows=m["training_rows"],
                test_rows=m["test_rows"],
                dataset_summary=f"Time-split 80/20 on {building.name} hourly readings.",
                is_active=is_best,
                trained_by=user,
            )
            summary_models.append(
                {
                    "id": mv.id,
                    "building": building.name,
                    "model_type": m["model_type"],
                    "version": m["version"],
                    "metrics": m["metrics"],
                    "is_best": is_best,
                }
            )
            if is_best:
                best_ver_obj = mv
                best_model_id = mv.id
                best_model_type = m["model_type"]

        # Replace previous predictions for this building with fresh forecasts + evaluation
        Prediction.objects.filter(building=building).delete()
        all_rows = res["evaluation_rows"] + res["forecasts"]
        Prediction.objects.bulk_create(
            [
                Prediction(
                    building=building,
                    model_version=best_ver_obj,
                    horizon=p["horizon"],
                    target_timestamp=p["target_timestamp"],
                    predicted_kwh=p["predicted_kwh"],
                    actual_kwh=p.get("actual_kwh"),
                    lower_bound_kwh=p.get("lower_bound_kwh"),
                    upper_bound_kwh=p.get("upper_bound_kwh"),
                    estimated_cost=round(p["predicted_kwh"] * rate, 2),
                    is_synthetic_basis=res.get("is_synthetic_basis", False),
                )
                for p in all_rows
            ],
            batch_size=500,
        )
        total_preds += len(all_rows)

    return {
        "buildings_processed": len(buildings),
        "predictions_created": total_preds,
        "best_model_id": best_model_id,
        "best_model_type": best_model_type,
        "models": summary_models,
    }
