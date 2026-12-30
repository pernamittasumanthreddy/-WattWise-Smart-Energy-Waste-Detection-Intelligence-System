from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Organization(TimeStampedModel):
    REPORTING_PERIOD_CHOICES = [
        ("monthly", "Monthly"),
        ("quarterly", "Quarterly"),
        ("yearly", "Yearly"),
    ]

    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=220, unique=True)
    industry = models.CharField(max_length=120, blank=True, default="Commercial")
    address = models.TextField(blank=True, default="")
    contact_email = models.EmailField(blank=True, default="")
    monthly_energy_target_kwh = models.DecimalField(max_digits=14, decimal_places=2, default=50000)
    monthly_budget = models.DecimalField(max_digits=14, decimal_places=2, default=8000)
    reporting_period = models.CharField(max_length=20, choices=REPORTING_PERIOD_CHOICES, default="monthly")
    currency = models.CharField(max_length=10, default="USD")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class OrganizationMembership(TimeStampedModel):
    ROLE_CHOICES = [
        ("super_admin", "Super Administrator"),
        ("org_admin", "Organization Administrator"),
        ("facility_manager", "Facility Manager"),
        ("energy_analyst", "Energy Analyst"),
        ("building_operator", "Building Operator"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships"
    )
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="memberships"
    )
    role = models.CharField(max_length=30, choices=ROLE_CHOICES, default="building_operator")
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("user", "organization")
        ordering = ["organization__name", "user__email"]

    def __str__(self):
        return f"{self.user} @ {self.organization} ({self.role})"
