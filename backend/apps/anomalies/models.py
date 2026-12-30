from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class AnomalyDetection(TimeStampedModel):
    SEVERITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]
    STATUS_CHOICES = [
        ("open", "Open"),
        ("investigating", "Investigating"),
        ("resolved", "Resolved"),
        ("false_positive", "False Positive"),
    ]

    building = models.ForeignKey(
        "buildings.Building", on_delete=models.CASCADE, related_name="anomalies"
    )
    floor = models.ForeignKey(
        "buildings.Floor", on_delete=models.SET_NULL, null=True, blank=True, related_name="anomalies"
    )
    zone = models.ForeignKey(
        "buildings.Zone", on_delete=models.SET_NULL, null=True, blank=True, related_name="anomalies"
    )
    equipment = models.ForeignKey(
        "equipment.Equipment", on_delete=models.SET_NULL, null=True, blank=True, related_name="anomalies"
    )
    reading = models.ForeignKey(
        "energy.EnergyReading", on_delete=models.SET_NULL, null=True, blank=True, related_name="anomalies"
    )
    model_version = models.ForeignKey(
        "predictions.MLModelVersion",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="anomalies",
    )
    detected_at = models.DateTimeField(db_index=True)
    observed_kwh = models.FloatField()
    baseline_kwh = models.FloatField()
    deviation_pct = models.FloatField(default=0.0)
    anomaly_score = models.FloatField(help_text="Normalized score (higher = more unusual)")
    raw_model_score = models.FloatField(default=0.0)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="medium")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")
    summary = models.CharField(max_length=300, blank=True, default="")
    # Diagnostic context ONLY — never causal proof
    contributing_indicators = models.JSONField(default=list, blank=True)
    is_synthetic = models.BooleanField(default=False)

    class Meta:
        ordering = ["-detected_at"]
        indexes = [
            models.Index(fields=["building", "status", "-detected_at"]),
            models.Index(fields=["severity", "-detected_at"]),
        ]

    def __str__(self):
        return f"[{self.severity}] {self.building.name} @ {self.detected_at}: {self.observed_kwh} kWh"


class AnomalyReview(TimeStampedModel):
    DECISION_CHOICES = [
        ("confirmed", "Confirmed Anomaly"),
        ("investigating", "Needs Investigation"),
        ("resolved", "Resolved"),
        ("false_positive", "False Positive"),
    ]

    anomaly = models.ForeignKey(
        AnomalyDetection, on_delete=models.CASCADE, related_name="reviews"
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="anomaly_reviews"
    )
    decision = models.CharField(max_length=25, choices=DECISION_CHOICES)
    notes = models.TextField(blank=True, default="")
    root_cause_notes = models.TextField(blank=True, default="")
    feedback_for_retraining = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]


class WasteFinding(TimeStampedModel):
    PATTERN_CHOICES = [
        ("outside_operating_hours", "Outside Operating Hours"),
        ("overnight_high_usage", "Unusually High Overnight Consumption"),
        ("equipment_overconsumption", "Equipment Consuming Above Expected"),
        ("sudden_spike", "Sudden Consumption Spike"),
        ("repeated_high_consumption", "Repeated High-Consumption Period"),
        ("above_target", "Persistent Above Building Target"),
        ("weekend_unusual", "Unusual Weekend Consumption"),
        ("idle_equipment", "Idle Equipment Consumption"),
    ]
    CLASSIFICATION_CHOICES = [
        ("possible_waste", "Possible Waste (Requires Inspection)"),
        ("confirmed_waste", "Confirmed Waste"),
    ]
    SEVERITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]
    STATUS_CHOICES = [
        ("open", "Open"),
        ("investigating", "Investigating"),
        ("confirmed", "Confirmed"),
        ("resolved", "Resolved"),
        ("dismissed", "Dismissed"),
    ]

    building = models.ForeignKey(
        "buildings.Building", on_delete=models.CASCADE, related_name="waste_findings"
    )
    floor = models.ForeignKey(
        "buildings.Floor", on_delete=models.SET_NULL, null=True, blank=True, related_name="waste_findings"
    )
    zone = models.ForeignKey(
        "buildings.Zone", on_delete=models.SET_NULL, null=True, blank=True, related_name="waste_findings"
    )
    equipment = models.ForeignKey(
        "equipment.Equipment", on_delete=models.SET_NULL, null=True, blank=True, related_name="waste_findings"
    )
    pattern_type = models.CharField(max_length=40, choices=PATTERN_CHOICES)
    classification = models.CharField(
        max_length=25, choices=CLASSIFICATION_CHOICES, default="possible_waste"
    )
    detected_date = models.DateField(db_index=True)
    observed_kwh = models.FloatField()
    expected_baseline_kwh = models.FloatField()
    estimated_excess_kwh = models.FloatField()
    estimated_excess_cost = models.FloatField(default=0.0)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="medium")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")
    suggested_investigation = models.TextField(blank=True, default="")
    evidence_summary = models.TextField(blank=True, default="")
    is_synthetic = models.BooleanField(default=False)

    class Meta:
        ordering = ["-detected_date", "-estimated_excess_kwh"]
        indexes = [
            models.Index(fields=["building", "status", "-detected_date"]),
        ]

    def __str__(self):
        return f"{self.get_pattern_type_display()} - {self.building.name} ({self.estimated_excess_kwh} kWh)"
