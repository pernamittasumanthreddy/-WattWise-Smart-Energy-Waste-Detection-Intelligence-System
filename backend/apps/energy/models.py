from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class DatasetImport(TimeStampedModel):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("completed_with_errors", "Completed with Errors"),
        ("failed", "Failed"),
    ]

    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="dataset_imports"
    )
    building = models.ForeignKey(
        "buildings.Building",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="dataset_imports",
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="dataset_imports",
    )
    file = models.FileField(upload_to="imports/%Y/%m/", null=True, blank=True)
    file_name = models.CharField(max_length=255)
    file_type = models.CharField(max_length=20, default="csv")
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="pending")
    total_rows = models.PositiveIntegerField(default=0)
    imported_rows = models.PositiveIntegerField(default=0)
    duplicate_rows = models.PositiveIntegerField(default=0)
    failed_rows = models.PositiveIntegerField(default=0)
    error_report = models.JSONField(default=list, blank=True)
    is_synthetic = models.BooleanField(default=False)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.file_name} ({self.status})"


class EnergyReading(TimeStampedModel):
    SOURCE_CHOICES = [
        ("manual", "Manual Entry"),
        ("csv_import", "CSV/Excel Import"),
        ("meter", "Smart Meter"),
        ("synthetic", "Synthetic Generator"),
    ]

    building = models.ForeignKey(
        "buildings.Building", on_delete=models.CASCADE, related_name="energy_readings"
    )
    floor = models.ForeignKey(
        "buildings.Floor",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="energy_readings",
    )
    zone = models.ForeignKey(
        "buildings.Zone",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="energy_readings",
    )
    equipment = models.ForeignKey(
        "equipment.Equipment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="energy_readings",
    )
    meter = models.ForeignKey(
        "equipment.EnergyMeter",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="energy_readings",
    )
    dataset_import = models.ForeignKey(
        DatasetImport,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="readings",
    )
    timestamp = models.DateTimeField(db_index=True)
    kwh = models.FloatField()
    voltage = models.FloatField(null=True, blank=True)
    current = models.FloatField(null=True, blank=True)
    power_kw = models.FloatField(null=True, blank=True)
    power_factor = models.FloatField(null=True, blank=True)
    temperature_c = models.FloatField(null=True, blank=True)
    operating_state = models.CharField(
        max_length=20,
        blank=True,
        default="",
        help_text="Optional operating state (running, idle, off) when supplied by source.",
    )
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="manual")
    is_synthetic = models.BooleanField(default=False)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["building", "timestamp"]),
            models.Index(fields=["building", "zone", "timestamp"]),
            models.Index(fields=["equipment", "timestamp"]),
            models.Index(fields=["timestamp"]),
        ]

    def __str__(self):
        return f"{self.building.name} @ {self.timestamp}: {self.kwh} kWh"
