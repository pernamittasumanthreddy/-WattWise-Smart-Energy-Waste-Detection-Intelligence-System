from django.contrib.auth.password_validation import validate_password
from django.utils.text import slugify
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.accounts.models import LoginHistory, User
from apps.organizations.models import Organization, OrganizationMembership


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    organization_name = serializers.CharField(
        source="primary_organization.name", read_only=True, default=None
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "job_title",
            "phone",
            "primary_organization",
            "organization_name",
            "is_active",
            "last_login",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "last_login", "created_at", "updated_at"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, required=False)
    organization_name = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = [
            "email",
            "first_name",
            "last_name",
            "password",
            "password_confirm",
            "role",
            "job_title",
            "phone",
            "organization_name",
        ]

    def validate(self, attrs):
        pw = attrs.get("password")
        pw2 = attrs.pop("password_confirm", None)
        if pw2 is not None and pw != pw2:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        validate_password(pw)
        # Prevent self-escalation to super_admin via public registration
        if attrs.get("role") == User.Role.SUPER_ADMIN:
            attrs["role"] = User.Role.ORG_ADMIN
        return attrs

    def create(self, validated_data):
        org_name = validated_data.pop("organization_name", "").strip()
        password = validated_data.pop("password")
        if org_name:
            base_slug = slugify(org_name) or "organization"
            slug = base_slug
            i = 1
            while Organization.objects.filter(slug=slug).exists():
                i += 1
                slug = f"{base_slug}-{i}"
            org = Organization.objects.create(name=org_name, slug=slug)
        else:
            org = Organization.objects.first()
            if org is None:
                org = Organization.objects.create(
                    name="Default Organization", slug="default-organization"
                )
        user = User.objects.create_user(
            password=password,
            primary_organization=org,
            **validated_data,
        )
        OrganizationMembership.objects.get_or_create(
            user=user, organization=org, defaults={"role": user.role}
        )
        return user


class WattWiseTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = "email"

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        token["role"] = user.role
        token["full_name"] = user.full_name
        token["organization_id"] = user.primary_organization_id
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class UserAdminCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "password",
            "role",
            "job_title",
            "phone",
            "primary_organization",
            "is_active",
        ]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        if user.primary_organization:
            OrganizationMembership.objects.get_or_create(
                user=user,
                organization=user.primary_organization,
                defaults={"role": user.role},
            )
        return user


class LoginHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginHistory
        fields = ["id", "ip_address", "user_agent", "success", "created_at"]
