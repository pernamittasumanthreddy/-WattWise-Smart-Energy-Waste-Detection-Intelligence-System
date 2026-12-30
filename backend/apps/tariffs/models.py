from decimal import Decimal
from django.db import models

from apps.common.models import TimeStampedModel


class EnergyTariff(TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="tariffs"
    )
    name = models.CharField(max_length=150)
    currency = models.CharField(max_length=10, default="USD")
    base_rate_per_kwh = models.DecimalField(max_digits=10, decimal_places=4, default=Decimal("0.1500"))
    peak_rate_per_kwh = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    off_peak_rate_per_kwh = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    peak_start_hour = models.PositiveSmallIntegerField(default=9)
    peak_end_hour = models.PositiveSmallIntegerField(default=20)
    demand_charge_per_kw = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    fixed_monthly_charge = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    # Optional slab pricing: [{"up_to_kwh": 1000, "rate": 0.12}, {"up_to_kwh": 5000, "rate": 0.16}, {"up_to_kwh": null, "rate": 0.21}]
    slabs = models.JSONField(default=list, blank=True)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-is_default", "name"]

    def __str__(self):
        return f"{self.name} ({self.currency} {self.base_rate_per_kwh}/kWh)"

    def calculate_cost(self, total_kwh: float, include_fixed: bool = False) -> dict:
        """Calculate cost using configured slabs if present, otherwise flat base rate."""
        kwh = max(float(total_kwh or 0), 0.0)
        energy_cost = 0.0
        breakdown = []

        if self.slabs and isinstance(self.slabs, list):
            remaining = kwh
            prev_limit = 0.0
            for slab in self.slabs:
                if remaining <= 0:
                    break
                limit = slab.get("up_to_kwh")
                rate = float(slab.get("rate", self.base_rate_per_kwh))
                if limit is None or limit == "":
                    used = remaining
                else:
                    span = max(float(limit) - prev_limit, 0.0)
                    used = min(remaining, span)
                    prev_limit = float(limit)
                cost = used * rate
                energy_cost += cost
                breakdown.append({"kwh": round(used, 2), "rate": rate, "cost": round(cost, 2)})
                remaining -= used
            if remaining > 0:
                rate = float(self.base_rate_per_kwh)
                cost = remaining * rate
                energy_cost += cost
                breakdown.append({"kwh": round(remaining, 2), "rate": rate, "cost": round(cost, 2)})
        else:
            rate = float(self.base_rate_per_kwh)
            energy_cost = kwh * rate
            breakdown.append({"kwh": round(kwh, 2), "rate": rate, "cost": round(energy_cost, 2)})

        fixed = float(self.fixed_monthly_charge) if include_fixed else 0.0
        total = energy_cost + fixed
        return {
            "kwh": round(kwh, 2),
            "energy_cost": round(energy_cost, 2),
            "fixed_charge": round(fixed, 2),
            "total_cost": round(total, 2),
            "currency": self.currency,
            "method": "tiered_slabs" if (self.slabs and isinstance(self.slabs, list)) else "flat_rate",
            "effective_rate": round(energy_cost / kwh, 4) if kwh > 0 else float(self.base_rate_per_kwh),
            "breakdown": breakdown,
        }


class UtilityBill(TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="utility_bills"
    )
    building = models.ForeignKey(
        "buildings.Building", on_delete=models.CASCADE, related_name="utility_bills"
    )
    tariff = models.ForeignKey(
        EnergyTariff, on_delete=models.SET_NULL, null=True, blank=True, related_name="utility_bills"
    )
    billing_period_start = models.DateField()
    billing_period_end = models.DateField()
    recorded_kwh = models.DecimalField(max_digits=14, decimal_places=2)
    recorded_amount = models.DecimalField(max_digits=14, decimal_places=2)
    estimated_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-billing_period_end"]

    def __str__(self):
        return f"{self.building.name} ({self.billing_period_start} to {self.billing_period_end})"
