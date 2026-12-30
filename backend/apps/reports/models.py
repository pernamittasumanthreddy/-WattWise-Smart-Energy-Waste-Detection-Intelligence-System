from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class EnergyReport(TimeStampedModel):
    REPORT_TYPES = [
        ("daily", "Daily Energy Report"),
        ("weekly", "Weekly Energy Report"),
        ("monthly", "Monthly Consumption Report"),
        ("building_comparison", "Building Comparison Report"),
        ("anomaly", "Anomaly Detection Report"),
        ("waste", "Energy Wastage Report"),
        ("cost", "Cost Analysis Report"),
        ("recommendation", "Energy-Saving Recommendation Report"),
    ]
    FORMAT_CHOICES = [
        ("pdf", "PDF"),
        ("csv", "CSV"),
        ("xlsx", "Excel (XLSX)"),
    ]

    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="reports"
    )
    building = models.ForeignKey(
        "buildings.Building",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports",
    )
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="generated_reports",
    )
    title = models.CharField(max_length=220)
    report_type = models.CharField(max_length=30, choices=REPORT_TYPES)
    file_format = models.CharField(max_length=10, choices=FORMAT_CHOICES, default="pdf")
    date_start = models.DateField(null=True, blank=True)
    date_end = models.DateField(null=True, blank=True)
    file = models.FileField(upload_to="reports/%Y/%m/", null=True, blank=True)
    summary_data = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.file_format.upper()})"
