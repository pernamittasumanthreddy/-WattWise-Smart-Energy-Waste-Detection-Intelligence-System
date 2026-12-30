import csv
import io
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from django.core.files.base import ContentFile
from django.db.models import Avg, Sum
from django.db.models.functions import Coalesce, TruncDate
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from apps.anomalies.models import AnomalyDetection, WasteFinding
from apps.buildings.models import Building
from apps.energy.models import EnergyReading
from apps.recommendations.models import Recommendation


def _collect_report_rows(report_type, buildings, date_start=None, date_end=None):
    b_ids = [b.id for b in buildings]
    readings = EnergyReading.objects.filter(building_id__in=b_ids)
    if date_start:
        readings = readings.filter(timestamp__date__gte=date_start)
    if date_end:
        readings = readings.filter(timestamp__date__lte=date_end)

    if report_type in ("daily", "weekly", "monthly"):
        rows = list(
            readings.annotate(day=TruncDate("timestamp"))
            .values("day", "building__name")
            .annotate(total_kwh=Sum("kwh"), avg_kwh=Avg("kwh"))
            .order_by("-day")[:200]
        )
        headers = ["Date", "Building", "Total kWh", "Avg kWh"]
        data = [
            [str(r["day"]), r["building__name"], round(float(r["total_kwh"] or 0), 2), round(float(r["avg_kwh"] or 0), 2)]
            for r in rows
        ]
        summary = {"total_kwh": round(float(readings.aggregate(t=Coalesce(Sum("kwh"), 0.0))["t"]), 2), "rows": len(data)}
        return headers, data, summary

    if report_type == "building_comparison":
        headers = ["Building", "Type", "Area (sqm)", "Total kWh", "Intensity (kWh/sqm)", "Est. Cost"]
        data = []
        for b in buildings:
            kwh = float(readings.filter(building=b).aggregate(t=Coalesce(Sum("kwh"), 0.0))["t"])
            rate = float(b.tariff.base_rate_per_kwh) if b.tariff else 0.15
            data.append([
                b.name,
                b.get_building_type_display(),
                float(b.area_sqm),
                round(kwh, 2),
                round(kwh / max(float(b.area_sqm), 1.0), 2),
                round(kwh * rate, 2),
            ])
        summary = {"buildings": len(data), "total_kwh": round(sum(r[3] for r in data), 2)}
        return headers, data, summary

    if report_type == "anomaly":
        qs = AnomalyDetection.objects.filter(building_id__in=b_ids).select_related("building", "zone", "equipment")
        if date_start:
            qs = qs.filter(detected_at__date__gte=date_start)
        if date_end:
            qs = qs.filter(detected_at__date__lte=date_end)
        headers = ["Timestamp", "Building", "Location", "Observed kWh", "Baseline kWh", "Severity", "Status"]
        data = [
            [
                a.detected_at.strftime("%Y-%m-%d %H:%M"),
                a.building.name,
                a.equipment.name if a.equipment else (a.zone.name if a.zone else "Whole Building"),
                round(a.observed_kwh, 2),
                round(a.baseline_kwh, 2),
                a.severity,
                a.status,
            ]
            for a in qs[:200]
        ]
        summary = {"anomalies": qs.count(), "open": qs.filter(status="open").count()}
        return headers, data, summary

    if report_type == "waste":
        qs = WasteFinding.objects.filter(building_id__in=b_ids).select_related("building")
        headers = ["Date", "Building", "Pattern", "Classification", "Excess kWh", "Est. Cost", "Severity", "Status"]
        data = [
            [
                str(w.detected_date),
                w.building.name,
                w.get_pattern_type_display(),
                w.get_classification_display(),
                round(w.estimated_excess_kwh, 2),
                round(w.estimated_excess_cost, 2),
                w.severity,
                w.status,
            ]
            for w in qs[:200]
        ]
        summary = {
            "findings": qs.count(),
            "excess_kwh": round(sum(r[4] for r in data), 2),
            "excess_cost": round(sum(r[5] for r in data), 2),
        }
        return headers, data, summary

    if report_type == "cost":
        headers = ["Building", "Total kWh", "Rate (/kWh)", "Est. Energy Cost", "Monthly Target kWh", "Status"]
        data = []
        for b in buildings:
            kwh = float(readings.filter(building=b).aggregate(t=Coalesce(Sum("kwh"), 0.0))["t"])
            rate = float(b.tariff.base_rate_per_kwh) if b.tariff else 0.15
            cost = round(kwh * rate, 2)
            status = "Over Target" if kwh > float(b.monthly_target_kwh) else "On Track"
            data.append([b.name, round(kwh, 2), rate, cost, float(b.monthly_target_kwh), status])
        summary = {"total_cost": round(sum(r[3] for r in data), 2), "buildings": len(data)}
        return headers, data, summary

    # recommendation report
    qs = Recommendation.objects.filter(building_id__in=b_ids).select_related("building")
    headers = ["Building", "Recommendation", "Priority", "Difficulty", "Est. kWh Savings", "Est. Cost Savings", "Status"]
    data = [
        [
            r.building.name,
            r.title,
            r.priority,
            r.difficulty,
            round(r.estimated_kwh_savings, 2),
            round(r.estimated_cost_savings, 2),
            r.status,
        ]
        for r in qs[:200]
    ]
    summary = {
        "recommendations": qs.count(),
        "potential_kwh_savings": round(sum(r[4] for r in data), 2),
        "potential_cost_savings": round(sum(r[5] for r in data), 2),
    }
    return headers, data, summary


def _make_chart_png(headers, data, title):
    if not data or len(headers) < 4:
        return None
    try:
        labels = [str(r[0])[:16] for r in data[:12]]
        # pick first numeric column after index 1
        val_idx = None
        for i in range(1, len(headers)):
            if isinstance(data[0][i], (int, float)):
                val_idx = i
                break
        if val_idx is None:
            return None
        values = [float(r[val_idx]) for r in data[:12]]

        fig, ax = plt.subplots(figsize=(6.5, 2.7), dpi=130)
        fig.patch.set_facecolor("#F6F4EC")
        ax.set_facecolor("#FFFFFF")
        ax.bar(range(len(labels)), values, color="#123529", edgecolor="#B8F25A", linewidth=0.8)
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=28, ha="right", fontsize=7, color="#151A17")
        ax.set_ylabel(headers[val_idx], fontsize=8, color="#151A17")
        ax.set_title(title, fontsize=10, fontweight="bold", color="#0D261D", pad=8)
        ax.grid(axis="y", linestyle="--", alpha=0.35, color="#5E7766")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        buf = io.BytesIO()
        plt.savefig(buf, format="png", dpi=130)
        plt.close(fig)
        buf.seek(0)
        return buf
    except Exception:
        return None


def build_report_file(report):
    buildings = (
        [report.building]
        if report.building
        else list(Building.objects.filter(organization=report.organization).select_related("tariff"))
    )
    headers, data, summary = _collect_report_rows(
        report.report_type, buildings, report.date_start, report.date_end
    )
    report.summary_data = summary

    safe_name = f"wattwise_{report.report_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    if report.file_format == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(headers)
        writer.writerows(data)
        report.file.save(f"{safe_name}.csv", ContentFile(buf.getvalue().encode("utf-8")), save=False)
    elif report.file_format == "xlsx":
        df = pd.DataFrame(data, columns=headers)
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Report")
        report.file.save(f"{safe_name}.xlsx", ContentFile(buf.getvalue()), save=False)
    else:
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=0.6 * inch, bottomMargin=0.6 * inch)
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "WWTitle", parent=styles["Heading1"], textColor=colors.HexColor("#0D261D"), fontSize=18, spaceAfter=6
        )
        sub_style = ParagraphStyle(
            "WWSub", parent=styles["Normal"], textColor=colors.HexColor("#5E7766"), fontSize=9, spaceAfter=12
        )
        elements = [
            Paragraph("WattWise — Smart Energy Intelligence Report", title_style),
            Paragraph(
                f"{report.title} | Type: {report.get_report_type_display()} | "
                f"Organization: {report.organization.name} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}",
                sub_style,
            ),
        ]
        if summary:
            summary_str = " &nbsp; • &nbsp; ".join(
                f"<b>{k.replace('_', ' ').title()}:</b> {v}" for k, v in summary.items()
            )
            elements.append(Paragraph(summary_str, styles["Normal"]))
            elements.append(Spacer(1, 12))

        chart_buf = _make_chart_png(headers, data, report.get_report_type_display())
        if chart_buf:
            elements.append(Image(chart_buf, width=6.4 * inch, height=2.6 * inch))
            elements.append(Spacer(1, 12))

        table_rows = [headers] + [[str(c)[:34] for c in row] for row in data[:60]]
        t = Table(table_rows, repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0D261D")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#F6F4EC")),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F5F1")]),
                    ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5CE")),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        elements.append(t)
        elements.append(Spacer(1, 10))
        elements.append(
            Paragraph(
                "Note: Cost and savings values are estimates derived from configured tariffs. "
                "Anomaly indicators represent diagnostic context, not causal proof.",
                sub_style,
            )
        )
        doc.build(elements)
        report.file.save(f"{safe_name}.pdf", ContentFile(buf.getvalue()), save=False)

    report.save()
    return report
