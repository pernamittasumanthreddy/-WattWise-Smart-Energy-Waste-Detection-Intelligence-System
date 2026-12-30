from django.db import models

from apps.common.models import TimeStampedModel


class Recommendation(TimeStampedModel):
    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]
    DIFFICULTY_CHOICES = [
        ("easy", "Easy"),
        ("moderate", "Moderate"),
        ("complex", "Complex"),
    ]
    STATUS_CHOICES = [
        ("proposed", "Proposed"),
        ("accepted", "Accepted"),
        ("in_progress", "In Progress"),
        ("implemented", "Implemented"),
        ("dismissed", "Dismissed"),
    ]

    building = models.ForeignKey(
        "buildings.Building", on_delete=models.CASCADE, related_name="recommendations"
    )
    floor = models.ForeignKey(
        "buildings.Floor", on_delete=models.SET_NULL, null=True, blank=True, related_name="recommendations"
    )
    zone = models.ForeignKey(
        "buildings.Zone", on_delete=models.SET_NULL, null=True, blank=True, related_name="recommendations"
    )
    equipment = models.ForeignKey(
        "equipment.Equipment", on_delete=models.SET_NULL, null=True, blank=True, related_name="recommendations"
    )
    category = models.CharField(max_length=80, default="General Efficiency")
    title = models.CharField(max_length=220)
    problem_detected = models.TextField()
    suggested_action = models.TextField()
    expected_benefit = models.TextField()
    estimated_kwh_savings = models.FloatField(default=0.0)
    estimated_cost_savings = models.FloatField(default=0.0)
    tariff_rate_used = models.FloatField(default=0.15)
    currency = models.CharField(max_length=10, default="USD")
    assumptions = models.TextField(blank=True, default="")
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default="medium")
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default="moderate")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="proposed")
    implemented_at = models.DateTimeField(null=True, blank=True)
    is_synthetic_basis = models.BooleanField(default=False)

    class Meta:
        ordering = ["-estimated_cost_savings", "-created_at"]

    def __str__(self):
        return f"{self.title} ({self.building.name})"
