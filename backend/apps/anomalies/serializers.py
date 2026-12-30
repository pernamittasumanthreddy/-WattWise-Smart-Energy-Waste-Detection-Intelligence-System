from rest_framework import serializers

from apps.anomalies.models import AnomalyDetection, AnomalyReview, WasteFinding


class AnomalyReviewSerializer(serializers.ModelSerializer):
    reviewer_name = serializers.CharField(source="reviewer.full_name", read_only=True, default=None)

    class Meta:
        model = AnomalyReview
        fields = [
            "id",
            "anomaly",
            "reviewer",
            "reviewer_name",
            "decision",
            "notes",
            "root_cause_notes",
            "feedback_for_retraining",
            "created_at",
        ]
        read_only_fields = ["id", "reviewer", "anomaly", "created_at"]


class AnomalyDetectionSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source="building.name", read_only=True)
    floor_name = serializers.CharField(source="floor.name", read_only=True, default=None)
    zone_name = serializers.CharField(source="zone.name", read_only=True, default=None)
    equipment_name = serializers.CharField(source="equipment.name", read_only=True, default=None)
    model_version_label = serializers.CharField(source="model_version.version", read_only=True, default=None)
    reviews = AnomalyReviewSerializer(many=True, read_only=True)

    class Meta:
        model = AnomalyDetection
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
            "reading",
            "model_version",
            "model_version_label",
            "detected_at",
            "observed_kwh",
            "baseline_kwh",
            "deviation_pct",
            "anomaly_score",
            "raw_model_score",
            "severity",
            "status",
            "summary",
            "contributing_indicators",
            "is_synthetic",
            "reviews",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class WasteFindingSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source="building.name", read_only=True)
    floor_name = serializers.CharField(source="floor.name", read_only=True, default=None)
    zone_name = serializers.CharField(source="zone.name", read_only=True, default=None)
    equipment_name = serializers.CharField(source="equipment.name", read_only=True, default=None)
    pattern_label = serializers.CharField(source="get_pattern_type_display", read_only=True)
    classification_label = serializers.CharField(source="get_classification_display", read_only=True)

    class Meta:
        model = WasteFinding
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
            "pattern_type",
            "pattern_label",
            "classification",
            "classification_label",
            "detected_date",
            "observed_kwh",
            "expected_baseline_kwh",
            "estimated_excess_kwh",
            "estimated_excess_cost",
            "severity",
            "status",
            "suggested_investigation",
            "evidence_summary",
            "is_synthetic",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
