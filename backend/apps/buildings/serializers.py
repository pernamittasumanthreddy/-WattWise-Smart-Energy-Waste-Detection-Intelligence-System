from rest_framework import serializers

from apps.buildings.models import Building, Floor, Room, Zone


class RoomSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    floor_name = serializers.CharField(source="zone.floor.name", read_only=True)
    building_name = serializers.CharField(source="zone.floor.building.name", read_only=True)

    class Meta:
        model = Room
        fields = [
            "id",
            "zone",
            "zone_name",
            "floor_name",
            "building_name",
            "name",
            "room_number",
            "occupancy_capacity",
            "area_sqm",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ZoneSerializer(serializers.ModelSerializer):
    floor_name = serializers.CharField(source="floor.name", read_only=True)
    building_id = serializers.IntegerField(source="floor.building_id", read_only=True)
    building_name = serializers.CharField(source="floor.building.name", read_only=True)
    room_count = serializers.IntegerField(read_only=True, default=0)
    equipment_count = serializers.IntegerField(read_only=True, default=0)
    total_kwh = serializers.FloatField(read_only=True, default=0.0)

    class Meta:
        model = Zone
        fields = [
            "id",
            "floor",
            "floor_name",
            "building_id",
            "building_name",
            "name",
            "zone_type",
            "area_sqm",
            "monthly_target_kwh",
            "description",
            "room_count",
            "equipment_count",
            "total_kwh",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class FloorSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source="building.name", read_only=True)
    zone_count = serializers.IntegerField(read_only=True, default=0)
    total_kwh = serializers.FloatField(read_only=True, default=0.0)

    class Meta:
        model = Floor
        fields = [
            "id",
            "building",
            "building_name",
            "name",
            "floor_number",
            "area_sqm",
            "monthly_target_kwh",
            "zone_count",
            "total_kwh",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class BuildingSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True)
    tariff_name = serializers.CharField(source="tariff.name", read_only=True, default=None)
    effective_rate = serializers.SerializerMethodField()
    floor_count = serializers.IntegerField(read_only=True, default=0)
    equipment_count = serializers.IntegerField(read_only=True, default=0)
    total_kwh = serializers.FloatField(read_only=True, default=0.0)
    open_anomalies = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Building
        fields = [
            "id",
            "organization",
            "organization_name",
            "name",
            "code",
            "address",
            "city",
            "building_type",
            "category",
            "area_sqm",
            "num_floors",
            "operating_start_hour",
            "operating_end_hour",
            "operates_weekends",
            "tariff",
            "tariff_name",
            "effective_rate",
            "monthly_target_kwh",
            "notes",
            "is_active",
            "floor_count",
            "equipment_count",
            "total_kwh",
            "open_anomalies",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_effective_rate(self, obj) -> float:
        if obj.tariff:
            return float(obj.tariff.base_rate_per_kwh)
        return 0.15

    def validate(self, attrs):
        start = attrs.get("operating_start_hour", getattr(self.instance, "operating_start_hour", 8))
        end = attrs.get("operating_end_hour", getattr(self.instance, "operating_end_hour", 19))
        if start > 23 or end > 24:
            raise serializers.ValidationError("Operating hours must be between 0 and 24.")
        return attrs
