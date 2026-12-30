from django.utils.text import slugify
from rest_framework import serializers

from apps.organizations.models import Organization, OrganizationMembership


class OrganizationSerializer(serializers.ModelSerializer):
    building_count = serializers.IntegerField(read_only=True, default=0)
    member_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "slug",
            "industry",
            "address",
            "contact_email",
            "monthly_energy_target_kwh",
            "monthly_budget",
            "reporting_period",
            "currency",
            "is_active",
            "building_count",
            "member_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "slug", "created_at", "updated_at"]

    def create(self, validated_data):
        base_slug = slugify(validated_data["name"]) or "org"
        slug = base_slug
        idx = 1
        while Organization.objects.filter(slug=slug).exists():
            idx += 1
            slug = f"{base_slug}-{idx}"
        validated_data["slug"] = slug
        return super().create(validated_data)


class OrganizationMembershipSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.CharField(source="user.full_name", read_only=True)
    organization_name = serializers.CharField(source="organization.name", read_only=True)

    class Meta:
        model = OrganizationMembership
        fields = [
            "id",
            "user",
            "user_email",
            "user_name",
            "organization",
            "organization_name",
            "role",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
