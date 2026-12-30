from datetime import timedelta

from django.db.models import Avg, Count, Q, Sum
from django.db.models.functions import Coalesce, ExtractHour, TruncDate, TruncMonth
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.anomalies.models import AnomalyDetection, WasteFinding
from apps.buildings.models import Building, Floor, Zone
from apps.common.permissions import get_user_organization_ids, is_super_admin
from apps.energy.models import EnergyReading
from apps.equipment.models import Equipment
from apps.maintenance.models import MaintenanceTask
from apps.predictions.models import Prediction
from apps.recommendations.models import Recommendation
from apps.tariffs.models import EnergyTariff, UtilityBill


def _scope_buildings(request):
    qs = Building.objects.select_related("organization", "tariff")
    if not is_super_admin(request.user):
        qs = qs.filter(organization_id__in=get_user_organization_ids(request.user))
    org_id = request.query_params.get("organization")
    if org_id:
        qs = qs.filter(organization_id=org_id)
    building_id = request.query_params.get("building")
    if building_id:
        qs = qs.filter(id=building_id)
    return qs


def _get_effective_tariff(buildings_qs):
    first_b = buildings_qs.first()
    if first_b and first_b.tariff:
        return first_b.tariff
    if first_b:
        default = EnergyTariff.objects.filter(
            organization=first_b.organization, is_default=True
        ).first()
        if default:
            return default
    return None


class DashboardAnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        buildings = _scope_buildings(request)
        building_ids = list(buildings.values_list("id", flat=True))

        readings = EnergyReading.objects.filter(building_id__in=building_ids)
        floor_id = request.query_params.get("floor")
        zone_id = request.query_params.get("zone")
        equipment_id = request.query_params.get("equipment")
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")

        if floor_id:
            readings = readings.filter(floor_id=floor_id)
        if zone_id:
            readings = readings.filter(zone_id=zone_id)
        if equipment_id:
            readings = readings.filter(equipment_id=equipment_id)
        if start_date:
            readings = readings.filter(timestamp__date__gte=start_date)
        if end_date:
            readings = readings.filter(timestamp__date__lte=end_date)

        totals = readings.aggregate(
            total_kwh=Coalesce(Sum("kwh"), 0.0),
            avg_kwh=Coalesce(Avg("kwh"), 0.0),
            count=Count("id"),
        )
        total_kwh = float(totals["total_kwh"])

        # Current month consumption (based on latest reading month if current month has no data)
        now = timezone.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        curr_month_kwh = float(
            readings.filter(timestamp__gte=month_start).aggregate(t=Coalesce(Sum("kwh"), 0.0))["t"]
        )
        if curr_month_kwh == 0 and totals["count"] > 0:
            latest_ts = readings.order_by("-timestamp").values_list("timestamp", flat=True).first()
            if latest_ts:
                ms = latest_ts.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                curr_month_kwh = float(
                    readings.filter(timestamp__gte=ms).aggregate(t=Coalesce(Sum("kwh"), 0.0))["t"]
                )

        tariff = _get_effective_tariff(buildings)
        currency = tariff.currency if tariff else "USD"
        base_rate = float(tariff.base_rate_per_kwh) if tariff else 0.15
        if tariff:
            est_bill = tariff.calculate_cost(curr_month_kwh, include_fixed=True)["total_cost"]
            total_est_cost = tariff.calculate_cost(total_kwh, include_fixed=False)["total_cost"]
        else:
            est_bill = round(curr_month_kwh * base_rate, 2)
            total_est_cost = round(total_kwh * base_rate, 2)

        anomalies_qs = AnomalyDetection.objects.filter(building_id__in=building_ids)
        if start_date:
            anomalies_qs = anomalies_qs.filter(detected_at__date__gte=start_date)
        if end_date:
            anomalies_qs = anomalies_qs.filter(detected_at__date__lte=end_date)
        anomalies_total = anomalies_qs.count()
        anomalies_open = anomalies_qs.filter(status__in=["open", "investigating"]).count()
        anomalies_critical = anomalies_qs.filter(severity__in=["high", "critical"], status="open").count()

        waste_qs = WasteFinding.objects.filter(building_id__in=building_ids)
        waste_kwh = float(waste_qs.aggregate(t=Coalesce(Sum("estimated_excess_kwh"), 0.0))["t"])
        waste_cost = float(waste_qs.aggregate(t=Coalesce(Sum("estimated_excess_cost"), 0.0))["t"])
        confirmed_waste = waste_qs.filter(classification="confirmed_waste").count()
        possible_waste = waste_qs.filter(classification="possible_waste").count()

        pred_qs = Prediction.objects.filter(
            building_id__in=building_ids, horizon="next_day"
        )
        predicted_next_kwh = float(pred_qs.aggregate(t=Coalesce(Sum("predicted_kwh"), 0.0))["t"])
        pred_week_kwh = float(
            Prediction.objects.filter(building_id__in=building_ids, horizon="next_week")
            .aggregate(t=Coalesce(Sum("predicted_kwh"), 0.0))["t"]
        )

        rec_qs = Recommendation.objects.filter(building_id__in=building_ids)
        potential_savings_kwh = float(
            rec_qs.exclude(status="dismissed").aggregate(t=Coalesce(Sum("estimated_kwh_savings"), 0.0))["t"]
        )
        potential_savings_cost = float(
            rec_qs.exclude(status="dismissed").aggregate(t=Coalesce(Sum("estimated_cost_savings"), 0.0))["t"]
        )
        implemented_savings_kwh = float(
            rec_qs.filter(status="implemented").aggregate(t=Coalesce(Sum("estimated_kwh_savings"), 0.0))["t"]
        )

        target_kwh = float(buildings.aggregate(t=Sum("monthly_target_kwh"))["t"] or 0.0)
        if target_kwh > 0 and curr_month_kwh > 0:
            ratio = curr_month_kwh / target_kwh
            efficiency_score = max(18.0, min(98.0, 100.0 - max(0.0, ratio - 0.85) * 75.0 - anomalies_open * 1.2))
        else:
            efficiency_score = 82.0 if totals["count"] > 0 else 0.0

        # Consumption trend (last 30 active dates)
        trend_rows = list(
            readings.annotate(day=TruncDate("timestamp"))
            .values("day")
            .annotate(kwh=Sum("kwh"), count=Count("id"))
            .order_by("day")
        )
        if len(trend_rows) > 45:
            trend_rows = trend_rows[-45:]
        trend = [
            {
                "date": str(r["day"]),
                "kwh": round(float(r["kwh"] or 0), 2),
                "estimated_cost": round(float(r["kwh"] or 0) * base_rate, 2),
            }
            for r in trend_rows
        ]

        # Anomaly counts per day overlay
        anom_by_day = {
            str(r["day"]): r["c"]
            for r in anomalies_qs.annotate(day=TruncDate("detected_at"))
            .values("day")
            .annotate(c=Count("id"))
        }
        for row in trend:
            row["anomalies"] = anom_by_day.get(row["date"], 0)

        # Building comparison
        building_comparison = []
        for b in buildings:
            bkwh = float(
                EnergyReading.objects.filter(building=b).aggregate(t=Coalesce(Sum("kwh"), 0.0))["t"]
            )
            brate = float(b.tariff.base_rate_per_kwh) if b.tariff else base_rate
            banom = AnomalyDetection.objects.filter(building=b, status__in=["open", "investigating"]).count()
            btarget = float(b.monthly_target_kwh or 1)
            building_comparison.append(
                {
                    "id": b.id,
                    "name": b.name,
                    "building_type": b.building_type,
                    "total_kwh": round(bkwh, 2),
                    "monthly_target_kwh": round(btarget, 2),
                    "estimated_cost": round(bkwh * brate, 2),
                    "open_anomalies": banom,
                    "intensity_kwh_per_sqm": round(bkwh / max(float(b.area_sqm or 1), 1.0), 2),
                }
            )

        # Equipment category breakdown
        cat_rows = list(
            readings.filter(equipment__isnull=False)
            .values("equipment__category")
            .annotate(kwh=Sum("kwh"))
            .order_by("-kwh")
        )
        category_breakdown = [
            {"category": r["equipment__category"].replace("_", " ").title(), "kwh": round(float(r["kwh"] or 0), 2)}
            for r in cat_rows
        ]

        # Zone breakdown
        zone_rows = list(
            readings.filter(zone__isnull=False)
            .values("zone__name", "floor__name")
            .annotate(kwh=Sum("kwh"))
            .order_by("-kwh")[:8]
        )
        zone_breakdown = [
            {"zone": r["zone__name"], "floor": r["floor__name"], "kwh": round(float(r["kwh"] or 0), 2)}
            for r in zone_rows
        ]

        pending_tasks = MaintenanceTask.objects.filter(
            building_id__in=building_ids, status__in=["pending", "in_progress"]
        ).count()
        synthetic_present = readings.filter(is_synthetic=True).exists()

        return Response(
            {
                "kpis": {
                    "total_kwh": round(total_kwh, 2),
                    "current_month_kwh": round(curr_month_kwh, 2),
                    "monthly_target_kwh": round(target_kwh, 2),
                    "estimated_bill": round(est_bill, 2),
                    "total_estimated_cost": round(total_est_cost, 2),
                    "currency": currency,
                    "tariff_rate": base_rate,
                    "anomalies_total": anomalies_total,
                    "anomalies_open": anomalies_open,
                    "anomalies_critical": anomalies_critical,
                    "potential_waste_kwh": round(waste_kwh, 2),
                    "potential_waste_cost": round(waste_cost, 2),
                    "confirmed_waste_count": confirmed_waste,
                    "possible_waste_count": possible_waste,
                    "predicted_next_day_kwh": round(predicted_next_kwh, 2),
                    "predicted_next_week_kwh": round(pred_week_kwh, 2),
                    "efficiency_score": round(efficiency_score, 1),
                    "potential_savings_kwh": round(potential_savings_kwh, 2),
                    "potential_savings_cost": round(potential_savings_cost, 2),
                    "implemented_savings_kwh": round(implemented_savings_kwh, 2),
                    "building_count": buildings.count(),
                    "equipment_count": Equipment.objects.filter(building_id__in=building_ids).count(),
                    "pending_maintenance_tasks": pending_tasks,
                    "reading_count": totals["count"],
                    "contains_synthetic_data": synthetic_present,
                },
                "trend": trend,
                "building_comparison": building_comparison,
                "category_breakdown": category_breakdown,
                "zone_breakdown": zone_breakdown,
                "recent_anomalies": list(
                    anomalies_qs.select_related("building", "zone", "equipment")
                    .values(
                        "id",
                        "building__name",
                        "zone__name",
                        "equipment__name",
                        "detected_at",
                        "observed_kwh",
                        "baseline_kwh",
                        "severity",
                        "status",
                        "summary",
                    )[:6]
                ),
            }
        )


class BuildingComparisonView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        buildings = _scope_buildings(request)
        items = []
        for b in buildings:
            readings = EnergyReading.objects.filter(building=b)
            total_kwh = float(readings.aggregate(t=Coalesce(Sum("kwh"), 0.0))["t"])
            avg_kwh = float(readings.aggregate(a=Coalesce(Avg("kwh"), 0.0))["a"])
            rate = float(b.tariff.base_rate_per_kwh) if b.tariff else 0.15
            waste = float(
                WasteFinding.objects.filter(building=b).aggregate(t=Coalesce(Sum("estimated_excess_kwh"), 0.0))["t"]
            )
            anom = AnomalyDetection.objects.filter(building=b).count()
            savings = float(
                Recommendation.objects.filter(building=b)
                .exclude(status="dismissed")
                .aggregate(t=Coalesce(Sum("estimated_kwh_savings"), 0.0))["t"]
            )
            items.append(
                {
                    "id": b.id,
                    "name": b.name,
                    "building_type": b.get_building_type_display(),
                    "area_sqm": float(b.area_sqm),
                    "total_kwh": round(total_kwh, 2),
                    "avg_reading_kwh": round(avg_kwh, 2),
                    "intensity": round(total_kwh / max(float(b.area_sqm), 1.0), 2),
                    "estimated_cost": round(total_kwh * rate, 2),
                    "waste_kwh": round(waste, 2),
                    "anomaly_count": anom,
                    "potential_savings_kwh": round(savings, 2),
                    "monthly_target_kwh": float(b.monthly_target_kwh),
                }
            )
        return Response({"buildings": items})


class CostAnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        buildings = _scope_buildings(request)
        building_ids = list(buildings.values_list("id", flat=True))
        tariff = _get_effective_tariff(buildings)
        currency = tariff.currency if tariff else "USD"
        base_rate = float(tariff.base_rate_per_kwh) if tariff else 0.15

        readings = EnergyReading.objects.filter(building_id__in=building_ids)
        monthly = list(
            readings.annotate(month=TruncMonth("timestamp"))
            .values("month")
            .annotate(kwh=Sum("kwh"))
            .order_by("month")
        )
        monthly_costs = []
        for m in monthly:
            kwh = float(m["kwh"] or 0)
            calc = tariff.calculate_cost(kwh, include_fixed=True) if tariff else {"total_cost": round(kwh * base_rate, 2)}
            monthly_costs.append(
                {
                    "month": m["month"].strftime("%Y-%m") if m["month"] else "",
                    "kwh": round(kwh, 2),
                    "estimated_cost": calc["total_cost"],
                }
            )

        building_costs = []
        for b in buildings:
            bkwh = float(EnergyReading.objects.filter(building=b).aggregate(t=Coalesce(Sum("kwh"), 0.0))["t"])
            btariff = b.tariff or tariff
            cost = btariff.calculate_cost(bkwh, include_fixed=True)["total_cost"] if btariff else round(bkwh * base_rate, 2)
            target_cost = float(b.monthly_target_kwh) * (float(btariff.base_rate_per_kwh) if btariff else base_rate)
            building_costs.append(
                {
                    "building_id": b.id,
                    "building_name": b.name,
                    "kwh": round(bkwh, 2),
                    "estimated_cost": cost,
                    "target_cost": round(target_cost, 2),
                    "overrun": round(max(0.0, cost - target_cost), 2),
                }
            )

        bills = list(
            UtilityBill.objects.filter(building_id__in=building_ids)
            .select_related("building")
            .values(
                "id",
                "building__name",
                "billing_period_start",
                "billing_period_end",
                "recorded_kwh",
                "recorded_amount",
                "estimated_amount",
            )[:12]
        )
        savings_achieved = float(
            Recommendation.objects.filter(building_id__in=building_ids, status="implemented")
            .aggregate(t=Coalesce(Sum("estimated_cost_savings"), 0.0))["t"]
        )
        savings_potential = float(
            Recommendation.objects.filter(building_id__in=building_ids)
            .exclude(status="dismissed")
            .aggregate(t=Coalesce(Sum("estimated_cost_savings"), 0.0))["t"]
        )

        return Response(
            {
                "currency": currency,
                "active_tariff": tariff.name if tariff else "Default Flat Rate (0.15/kWh)",
                "base_rate": base_rate,
                "monthly_costs": monthly_costs,
                "building_costs": building_costs,
                "bills_comparison": bills,
                "savings_achieved": round(savings_achieved, 2),
                "savings_potential": round(savings_potential, 2),
            }
        )


class HourlyProfileView(APIView):
    """Returns 24-hour average diurnal consumption profile (weekday vs weekend)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        buildings = _scope_buildings(request)
        building_ids = list(buildings.values_list("id", flat=True))
        qs = EnergyReading.objects.filter(building_id__in=building_ids)
        rows = (
            qs.annotate(hour=ExtractHour("timestamp"))
            .values("hour")
            .annotate(avg_kwh=Avg("kwh"), total_kwh=Sum("kwh"), count=Count("id"))
            .order_by("hour")
        )
        by_hour = {int(r["hour"]): r for r in rows if r["hour"] is not None}
        profile = []
        peak_hour = 0
        peak_val = -1.0
        for h in range(24):
            r = by_hour.get(h)
            avg_val = round(float(r["avg_kwh"] or 0.0), 3) if r else 0.0
            if avg_val > peak_val:
                peak_val = avg_val
                peak_hour = h
            profile.append(
                {
                    "hour": h,
                    "label": f"{h:02d}:00",
                    "avg_kwh": avg_val,
                    "total_kwh": round(float(r["total_kwh"] or 0.0), 2) if r else 0.0,
                    "reading_count": int(r["count"]) if r else 0,
                }
            )
        return Response(
            {
                "peak_hour": peak_hour,
                "peak_avg_kwh": round(max(peak_val, 0.0), 3),
                "hourly_profile": profile,
            }
        )
