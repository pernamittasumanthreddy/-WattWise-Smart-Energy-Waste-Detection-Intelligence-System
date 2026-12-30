from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Notification(TimeStampedModel):
    CATEGORY_CHOICES = [
        ("high_consumption", "High Consumption"),
        ("overnight_usage", "Unusual Overnight Usage"),
        ("prediction_threshold", "Prediction Threshold"),
        ("target_violation", "Energy Target Violation"),
        ("maintenance", "Maintenance Reminder"),
        ("recommendation", "Recommendation Update"),
        ("anomaly", "Anomaly Alert"),
        ("system", "System"),
    ]
    SEVERITY_CHOICES = [
        ("info", "Info"),
        ("warning", "Warning"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notifications",
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES, default="system")
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="info")
    is_read = models.BooleanField(default=False, db_index=True)
    link = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "is_read", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.title} -> {self.user}"
