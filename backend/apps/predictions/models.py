from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class MLModelVersion(TimeStampedModel):
    TASK_CHOICES = [
        ("anomaly_detection", "Anomaly Detection"),
        ("consumption_prediction", "Consumption Prediction"),
    ]
    MODEL_TYPE_CHOICES = [
        ("isolation_forest", "Isolation Forest"),
        ("linear_regression", "Linear Regression"),
        ("random_forest", "Random Forest Regressor"),
        ("gradient_boosting", "Gradient Boosting Regressor"),
    ]

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="ml_models",
    )
    name = models.CharField(max_length=150)
    task = models.CharField(max_length=35, choices=TASK_CHOICES)
    model_type = models.CharField(max_length=35, choices=MODEL_TYPE_CHOICES)
    version = models.CharField(max_length=40, db_index=True)
    artifact_path = models.CharField(max_length=500, blank=True, default="")
    metrics = models.JSONField(default=dict, blank=True)
    hyperparameters = models.JSONField(default=dict, blank=True)
    feature_columns = models.JSONField(default=list, blank=True)
    training_rows = models.PositiveIntegerField(default=0)
    test_rows = models.PositiveIntegerField(default=0)
    dataset_summary = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)
    trained_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="trained_models",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.version})"


class Prediction(TimeStampedModel):
    HORIZON_CHOICES = [
        ("next_day", "Next Day"),
        ("next_week", "Next Week"),
        ("next_month", "Next Month"),
        ("evaluation", "Test Evaluation"),
    ]

    building = models.ForeignKey(
        "buildings.Building", on_delete=models.CASCADE, related_name="predictions"
    )
    model_version = models.ForeignKey(
        MLModelVersion, on_delete=models.SET_NULL, null=True, blank=True, related_name="predictions"
    )
    horizon = models.CharField(max_length=20, choices=HORIZON_CHOICES, default="next_day")
    target_timestamp = models.DateTimeField(db_index=True)
    predicted_kwh = models.FloatField()
    actual_kwh = models.FloatField(null=True, blank=True)
    lower_bound_kwh = models.FloatField(null=True, blank=True)
    upper_bound_kwh = models.FloatField(null=True, blank=True)
    estimated_cost = models.FloatField(default=0.0)
    is_synthetic_basis = models.BooleanField(default=False)

    class Meta:
        ordering = ["target_timestamp"]
        indexes = [
            models.Index(fields=["building", "horizon", "target_timestamp"]),
        ]

    def __str__(self):
        return f"{self.building.name} {self.horizon} @ {self.target_timestamp}: {self.predicted_kwh} kWh"
