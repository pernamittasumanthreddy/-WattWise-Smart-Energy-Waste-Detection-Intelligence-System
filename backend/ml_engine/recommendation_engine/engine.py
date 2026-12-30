from django.db.models import Avg, Sum
from django.db.models.functions import Coalesce

from apps.anomalies.models import AnomalyDetection, WasteFinding
from apps.energy.models import EnergyReading
from apps.equipment.models import Equipment
from apps.recommendations.models import Recommendation
from apps.tariffs.models import EnergyTariff


def _rate_and_currency(building):
    if building.tariff:
        return float(building.tariff.base_rate_per_kwh), building.tariff.currency
    default_t = EnergyTariff.objects.filter(
        organization=building.organization, is_default=True
    ).first()
    if default_t:
        return float(default_t.base_rate_per_kwh), default_t.currency
    return 0.15, "USD"


def generate_recommendations_for_buildings(buildings: list) -> dict:
    """Generate practical, data-driven energy-saving recommendations grounded in recorded readings."""
    created_count = 0

    for building in buildings:
        rate, currency = _rate_and_currency(building)
        readings = EnergyReading.objects.filter(building=building)
        if not readings.exists():
            continue

        is_synth = readings.filter(is_synthetic=True).exists()
        total_kwh = float(readings.aggregate(t=Coalesce(Sum("kwh"), 0.0))["t"])
        waste_qs = WasteFinding.objects.filter(building=building).exclude(status="dismissed")

        # 1. Off-hours / overnight waste
        off_hours_excess = float(
            waste_qs.filter(
                pattern_type__in=["outside_operating_hours", "overnight_high_usage"]
            ).aggregate(t=Coalesce(Sum("estimated_excess_kwh"), 0.0))["t"]
        )
        if off_hours_excess > 10:
            est_kwh = round(off_hours_excess * 0.65, 2)
            _upsert_rec(
                building=building,
                category="Scheduling & Controls",
                title=f"Review HVAC & lighting schedules outside operating hours in {building.name}",
                problem_detected=(
                    f"Detected {off_hours_excess:.1f} kWh of excess consumption outside scheduled operating "
                    f"hours ({building.operating_start_hour:02d}:00–{building.operating_end_hour:02d}:00)."
                ),
                suggested_action=(
                    "Audit BMS time-schedules, thermostat setbacks, and automated lighting shutoff timers "
                    "to eliminate non-essential base loads overnight."
                ),
                expected_benefit="Lowers idle overnight demand and reduces peak-to-base consumption ratio.",
                est_kwh=est_kwh,
                rate=rate,
                currency=currency,
                assumptions=f"Assumes 65% capture of flagged off-hours excess ({off_hours_excess:.1f} kWh) valued at configured tariff {currency} {rate:.4f}/kWh.",
                priority="high" if est_kwh > 150 else "medium",
                difficulty="easy",
                is_synth=is_synth,
            )
            created_count += 1

        # 2. Weekend unusual load
        wknd_excess = float(
            waste_qs.filter(pattern_type="weekend_unusual").aggregate(
                t=Coalesce(Sum("estimated_excess_kwh"), 0.0)
            )["t"]
        )
        if wknd_excess > 5 and not building.operates_weekends:
            est_kwh = round(wknd_excess * 0.7, 2)
            _upsert_rec(
                building=building,
                category="Weekend Shutdown",
                title=f"Implement automated weekend setback mode in {building.name}",
                problem_detected=f"Recorded {wknd_excess:.1f} kWh above expected weekend baseline despite non-weekend schedule.",
                suggested_action="Enable weekend occupancy setback rules for air handling units, chillers, and common-area lighting.",
                expected_benefit="Prevents recurring weekend energy drain with minimal operational disruption.",
                est_kwh=est_kwh,
                rate=rate,
                currency=currency,
                assumptions=f"Assumes 70% recovery of observed weekend excess at {currency} {rate:.4f}/kWh.",
                priority="high",
                difficulty="easy",
                is_synth=is_synth,
            )
            created_count += 1

        # 3. Equipment overconsumption / maintenance
        for eq in Equipment.objects.filter(building=building).select_related("zone"):
            eq_kwh = float(
                EnergyReading.objects.filter(equipment=eq).aggregate(t=Coalesce(Sum("kwh"), 0.0))["t"]
            )
            exp = float(eq.expected_monthly_kwh or 0)
            if exp > 0 and eq_kwh > exp * 1.15:
                excess = eq_kwh - exp
                est_kwh = round(excess * 0.6, 2)
                action = (
                    "Inspect refrigerant charge, coil fouling, and setpoint calibration (consider +1°C cooling setback)."
                    if eq.category == "air_conditioner"
                    else "Schedule preventive maintenance to check bearings, power factor, and load cycling."
                )
                _upsert_rec(
                    building=building,
                    floor=eq.floor,
                    zone=eq.zone,
                    equipment=eq,
                    category="Equipment Maintenance",
                    title=f"Inspect and tune {eq.name} ({eq.get_category_display()})",
                    problem_detected=(
                        f"{eq.name} logged {eq_kwh:.1f} kWh compared to {exp:.1f} kWh expected "
                        f"({((eq_kwh - exp) / exp) * 100:.1f}% above rated estimate)."
                    ),
                    suggested_action=action,
                    expected_benefit="Restores equipment efficiency toward nameplate baseline and lowers fault risk.",
                    est_kwh=est_kwh,
                    rate=rate,
                    currency=currency,
                    assumptions=f"Assumes 60% reduction of excess over expected baseline ({excess:.1f} kWh) at {currency} {rate:.4f}/kWh.",
                    priority="critical" if excess > exp * 0.4 else "high",
                    difficulty="moderate",
                    is_synth=is_synth,
                )
                created_count += 1

        # 4. Target overrun
        target = float(building.monthly_target_kwh or 0)
        if target > 0 and total_kwh > target * 1.05:
            overrun = total_kwh - target
            est_kwh = round(overrun * 0.5, 2)
            _upsert_rec(
                building=building,
                category="Target Governance",
                title=f"Close {overrun:.0f} kWh consumption gap against target in {building.name}",
                problem_detected=f"Recorded consumption ({total_kwh:.1f} kWh) exceeds configured target ({target:.1f} kWh).",
                suggested_action="Launch sub-meter audit of top 3 zones, stagger high-load startups, and verify LED/occupancy controls.",
                expected_benefit="Brings monthly load closer to efficiency budget and avoids higher tariff slabs.",
                est_kwh=est_kwh,
                rate=rate,
                currency=currency,
                assumptions=f"Estimate represents 50% of target overrun ({overrun:.1f} kWh) at flat base rate {currency} {rate:.4f}/kWh.",
                priority="high",
                difficulty="moderate",
                is_synth=is_synth,
            )
            created_count += 1

        # 5. Standby / lighting baseline suggestion if open anomalies exist
        anom_count = AnomalyDetection.objects.filter(building=building, status="open").count()
        if anom_count >= 3:
            avg_read = float(readings.aggregate(a=Coalesce(Avg("kwh"), 0.0))["a"])
            est_kwh = round(avg_read * anom_count * 0.35, 2)
            _upsert_rec(
                building=building,
                category="Anomaly Investigation",
                title=f"Investigate {anom_count} recurring anomalies & standby loads in {building.name}",
                problem_detected=f"{anom_count} open anomaly events were flagged by Isolation Forest.",
                suggested_action="Review diagnostic indicators for the highest-scoring anomalies, check plug loads, and replace aging lighting ballasts with smart LED fixtures.",
                expected_benefit="Prevents repeat spike events and reduces baseline variance.",
                est_kwh=est_kwh,
                rate=rate,
                currency=currency,
                assumptions=f"Conservative estimate: 35% of avg reading ({avg_read:.2f} kWh) per open anomaly at {currency} {rate:.4f}/kWh.",
                priority="medium",
                difficulty="moderate",
                is_synth=is_synth,
            )
            created_count += 1

    return {"created_or_updated": created_count, "buildings_analyzed": len(buildings)}


def _upsert_rec(
    building,
    category,
    title,
    problem_detected,
    suggested_action,
    expected_benefit,
    est_kwh,
    rate,
    currency,
    assumptions,
    priority,
    difficulty,
    is_synth,
    floor=None,
    zone=None,
    equipment=None,
):
    est_cost = round(est_kwh * rate, 2)
    Recommendation.objects.update_or_create(
        building=building,
        title=title,
        defaults={
            "floor": floor,
            "zone": zone,
            "equipment": equipment,
            "category": category,
            "problem_detected": problem_detected,
            "suggested_action": suggested_action,
            "expected_benefit": expected_benefit,
            "estimated_kwh_savings": est_kwh,
            "estimated_cost_savings": est_cost,
            "tariff_rate_used": rate,
            "currency": currency,
            "assumptions": assumptions,
            "priority": priority,
            "difficulty": difficulty,
            "is_synthetic_basis": is_synth,
        },
    )
