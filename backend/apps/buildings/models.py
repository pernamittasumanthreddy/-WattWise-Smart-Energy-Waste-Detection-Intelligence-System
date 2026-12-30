from django.db import models

from apps.common.models import TimeStampedModel


class Building(TimeStampedModel):
    BUILDING_TYPE_CHOICES = [
        ("residential", "Residential"),
        ("commercial", "Commercial"),
        ("educational", "Educational"),
        ("industrial", "Industrial"),
        ("hospital", "Hospital"),
        ("office", "Office"),
    ]

    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="buildings"
    )
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=40, blank=True, default="")
    address = models.TextField(blank=True, default="")
    city = models.CharField(max_length=120, blank=True, default="")
    building_type = models.CharField(max_length=30, choices=BUILDING_TYPE_CHOICES, default="office")
    category = models.CharField(max_length=100, blank=True, default="Standard")
    area_sqm = models.DecimalField(max_digits=12, decimal_places=2, default=1000)
    num_floors = models.PositiveIntegerField(default=1)
    operating_start_hour = models.PositiveSmallIntegerField(default=8)
    operating_end_hour = models.PositiveSmallIntegerField(default=19)
    operates_weekends = models.BooleanField(default=False)
    tariff = models.ForeignKey(
        "tariffs.EnergyTariff",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="buildings",
    )
    monthly_target_kwh = models.DecimalField(max_digits=14, decimal_places=2, default=10000)
    notes = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        unique_together = ("organization", "name")

    def __str__(self):
        return f"{self.name} ({self.get_building_type_display()})"


class Floor(TimeStampedModel):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name="floors")
    name = models.CharField(max_length=120)
    floor_number = models.IntegerField(default=1)
    area_sqm = models.DecimalField(max_digits=12, decimal_places=2, default=250)
    monthly_target_kwh = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)

    class Meta:
        ordering = ["building__name", "floor_number"]
        unique_together = ("building", "floor_number")

    def __str__(self):
        return f"{self.building.name} - {self.name}"


class Zone(TimeStampedModel):
    floor = models.ForeignKey(Floor, on_delete=models.CASCADE, related_name="zones")
    name = models.CharField(max_length=150)
    zone_type = models.CharField(max_length=80, blank=True, default="General")
    area_sqm = models.DecimalField(max_digits=12, decimal_places=2, default=100)
    monthly_target_kwh = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["floor__building__name", "floor__floor_number", "name"]
        unique_together = ("floor", "name")

    def __str__(self):
        return f"{self.floor} / {self.name}"


class Room(TimeStampedModel):
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name="rooms")
    name = models.CharField(max_length=120)
    room_number = models.CharField(max_length=40, blank=True, default="")
    occupancy_capacity = models.PositiveIntegerField(default=10)
    area_sqm = models.DecimalField(max_digits=10, decimal_places=2, default=25)

    class Meta:
        ordering = ["zone__name", "name"]
        unique_together = ("zone", "name")

    def __str__(self):
        return f"{self.zone.name} - {self.name}"
