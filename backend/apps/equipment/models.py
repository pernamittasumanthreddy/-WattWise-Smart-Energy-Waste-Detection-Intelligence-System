from django.db import models

from apps.common.models import TimeStampedModel


class Equipment(TimeStampedModel):
    CATEGORY_CHOICES = [
        ("air_conditioner", "Air Conditioner"),
        ("fan", "Fan"),
        ("lighting", "Lighting System"),
        ("computer", "Computer"),
        ("refrigerator", "Refrigerator"),
        ("pump", "Pump"),
        ("industrial_motor", "Industrial Motor"),
        ("elevator", "Elevator"),
        ("other", "Other Electrical Appliance"),
    ]
    STATUS_CHOICES = [
        ("active", "Active"),
        ("maintenance", "Under Maintenance"),
        ("idle", "Idle"),
        ("decommissioned", "Decommissioned"),
    ]

    building = models.ForeignKey(
        "buildings.Building", on_delete=models.CASCADE, related_name="equipment"
    )
    floor = models.ForeignKey(
        "buildings.Floor", on_delete=models.SET_NULL, null=True, blank=True, related_name="equipment"
    )
    zone = models.ForeignKey(
        "buildings.Zone", on_delete=models.SET_NULL, null=True, blank=True, related_name="equipment"
    )
    name = models.CharField(max_length=180)
    asset_tag = models.CharField(max_length=64, blank=True, default="")
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES, default="other")
    manufacturer = models.CharField(max_length=120, blank=True, default="")
    model_number = models.CharField(max_length=120, blank=True, default="")
    rated_power_kw = models.DecimalField(max_digits=10, decimal_places=3, default=1.0)
    expected_daily_hours = models.DecimalField(max_digits=5, decimal_places=2, default=8.0)
    expected_monthly_kwh = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    installed_date = models.DateField(null=True, blank=True)
    last_maintenance_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["building__name", "name"]
        verbose_name_plural = "Equipment"

    def save(self, *args, **kwargs):
        if not self.expected_monthly_kwh or float(self.expected_monthly_kwh) <= 0:
            self.expected_monthly_kwh = round(
                float(self.rated_power_kw) * float(self.expected_daily_hours) * 30.0, 2
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"


class EnergyMeter(TimeStampedModel):
    building = models.ForeignKey(
        "buildings.Building", on_delete=models.CASCADE, related_name="meters"
    )
    floor = models.ForeignKey(
        "buildings.Floor", on_delete=models.SET_NULL, null=True, blank=True, related_name="meters"
    )
    zone = models.ForeignKey(
        "buildings.Zone", on_delete=models.SET_NULL, null=True, blank=True, related_name="meters"
    )
    meter_id = models.CharField(max_length=80, unique=True)
    name = models.CharField(max_length=150)
    meter_type = models.CharField(max_length=50, default="smart_submeter")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["building__name", "meter_id"]

    def __str__(self):
        return f"{self.meter_id} - {self.name}"
