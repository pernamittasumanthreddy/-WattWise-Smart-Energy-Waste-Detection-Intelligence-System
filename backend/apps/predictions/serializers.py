from rest_framework import serializers

from apps.predictions.models import MLModelVersion, Prediction


class MLModelVersionSerializer(serializers.ModelSerializer):
    trained_by_name = serializers.CharField(source="trained_by.full_name", read_only=True, default=None)
    task_label = serializers.CharField(source="get_task_display", read_only=True, default=None)
    model_type_label = serializers.CharField(source="get_model_type_display", read_only=True)

    class Meta:
        model = MLModelVersion
        fields = [
            "id",
            "organization",
            "name",
            "task",
            "task_label",
            "model_type",
            "model_type_label",
            "version",
            "metrics",
            "hyperparameters",
            "feature_columns",
            "training_rows",
            "test_rows",
            "dataset_summary",
            "is_active",
            "trained_by",
            "trained_by_name",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class PredictionSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source="building.name", read_only=True)
    model_version_label = serializers.CharField(source="model_version.version", read_only=True, default=None)
    model_type = serializers.CharField(source="model_version.model_type", read_only=True, default=None)

    class Meta:
        model = Prediction
        fields = [
            "id",
            "building",
            "building_name",
            "model_version",
            "model_version_label",
            "model_type",
            "horizon",
            "target_timestamp",
            "predicted_kwh",
            "actual_kwh",
            "lower_bound_kwh",
            "upper_bound_kwh",
            "estimated_cost",
            "is_synthetic_basis",
            "created_at",
        ]
