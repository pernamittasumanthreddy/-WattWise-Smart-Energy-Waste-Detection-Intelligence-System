from rest_framework import serializers

from apps.energy.models import DatasetImport, EnergyReading


class EnergyReadingSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source="building.name", read_only=True)
    floor_name = serializers.CharField(source="floor.name", read_only=True, default=None)
    zone_name = serializers.CharField(source="zone.name", read_only=True, default=None)
    equipment_name = serializers.CharField(source="equipment.name", read_only=True, default=None)

    class Meta:
        model = EnergyReading
        fields = [
            "id",
            "building",
            "building_name",
            "floor",
            "floor_name",
            "zone",
            "zone_name",
            "equipment",
            "equipment_name",
            "meter",
            "dataset_import",
            "timestamp",
            "kwh",
            "voltage",
            "current",
            "power_kw",
            "power_factor",
            "temperature_c",
            "operating_state",
            "source",
            "is_synthetic",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "dataset_import", "created_at"]

    def validate_kwh(self, value):
        if value < 0:
            raise serializers.ValidationError("kWh consumption cannot be negative.")
        if value > 1_000_000:
            raise serializers.ValidationError("kWh reading exceeds plausible single-interval limit.")
        return value

    def validate_power_factor(self, value):
        if value is not None and (value < 0 or value > 1):
            raise serializers.ValidationError("Power factor must be between 0 and 1.")
        return value


class DatasetImportSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True)
    building_name = serializers.CharField(source="building.name", read_only=True, default=None)
    uploaded_by_name = serializers.CharField(source="uploaded_by.full_name", read_only=True, default=None)

    class Meta:
        model = DatasetImport
        fields = [
            "id",
            "organization",
            "organization_name",
            "building",
            "building_name",
            "uploaded_by",
            "uploaded_by_name",
            "file_name",
            "file_type",
            "status",
            "total_rows",
            "imported_rows",
            "duplicate_rows",
            "failed_rows",
            "error_report",
            "is_synthetic",
            "notes",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "uploaded_by",
            "file_name",
            "file_type",
            "status",
            "total_rows",
            "imported_rows",
            "duplicate_rows",
            "failed_rows",
            "error_report",
            "created_at",
        ]
