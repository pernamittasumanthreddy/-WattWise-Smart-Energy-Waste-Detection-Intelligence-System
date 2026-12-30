from rest_framework import serializers

from apps.equipment.models import EnergyMeter, Equipment


class EquipmentSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source="building.name", read_only=True)
    floor_name = serializers.CharField(source="floor.name", read_only=True, default=None)
    zone_name = serializers.CharField(source="zone.name", read_only=True, default=None)
    category_label = serializers.CharField(source="get_category_display", read_only=True)
    actual_kwh = serializers.FloatField(read_only=True, default=0.0)
    anomaly_count = serializers.IntegerField(read_only=True, default=0)
    efficiency_score = serializers.SerializerMethodField()

    class Meta:
        model = Equipment
        fields = [
            "id",
            "building",
            "building_name",
            "floor",
            "floor_name",
            "zone",
            "zone_name",
            "name",
            "asset_tag",
            "category",
            "category_label",
            "manufacturer",
            "model_number",
            "rated_power_kw",
            "expected_daily_hours",
            "expected_monthly_kwh",
            "actual_kwh",
            "anomaly_count",
            "efficiency_score",
            "status",
            "installed_date",
            "last_maintenance_date",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_efficiency_score(self, obj) -> float:
        expected = float(obj.expected_monthly_kwh or 0)
        actual = float(getattr(obj, "actual_kwh", 0) or 0)
        if expected <= 0 or actual <= 0:
            return 85.0
        ratio = actual / expected
        # 1.0 or lower is optimal; penalize excess and anomalies
        anomalies = int(getattr(obj, "anomaly_count", 0) or 0)
        if ratio <= 1.0:
            score = 98.0 - (1.0 - ratio) * 10.0
        else:
            score = 98.0 - (ratio - 1.0) * 60.0
        score -= anomalies * 3.0
        return round(max(10.0, min(100.0, score)), 1)


class EnergyMeterSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source="building.name", read_only=True)
    floor_name = serializers.CharField(source="floor.name", read_only=True, default=None)
    zone_name = serializers.CharField(source="zone.name", read_only=True, default=None)

    class Meta:
        model = EnergyMeter
        fields = [
            "id",
            "building",
            "building_name",
            "floor",
            "floor_name",
            "zone",
            "zone_name",
            "meter_id",
            "name",
            "meter_type",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
