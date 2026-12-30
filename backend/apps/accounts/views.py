import secrets
from datetime import timedelta

from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.accounts.models import LoginHistory, PasswordResetRequest, User
from apps.accounts.serializers import (
    ChangePasswordSerializer,
    LoginHistorySerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserAdminCreateSerializer,
    UserSerializer,
    WattWiseTokenObtainPairSerializer,
)
from apps.common.permissions import (
    ADMIN_ROLES,
    SUPER_ADMIN,
    get_user_organization_ids,
    is_super_admin,
    user_role,
)
from apps.common.utils import get_client_ip, log_audit


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        log_audit(user, "auth.register", "User", user.id, {"email": user.email}, user.primary_organization, request)
        return Response(
            {
                "user": UserSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(TokenObtainPairView):
    serializer_class = WattWiseTokenObtainPairSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request, *args, **kwargs):
        email = request.data.get("email", "")
        ip = get_client_ip(request)
        ua = request.META.get("HTTP_USER_AGENT", "")[:500]
        response = super().post(request, *args, **kwargs)
        user = User.objects.filter(email__iexact=email).first()
        if user:
            LoginHistory.objects.create(
                user=user, ip_address=ip, user_agent=ua, success=(response.status_code == 200)
            )
            if response.status_code == 200:
                user.last_login_ip = ip
                user.save(update_fields=["last_login_ip"])
                log_audit(user, "auth.login", "User", user.id, {"email": user.email}, user.primary_organization, request)
        return response


class RefreshView(TokenRefreshView):
    permission_classes = [AllowAny]


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        log_audit(request.user, "auth.logout", "User", request.user.id, {}, request.user.primary_organization, request)
        return Response({"detail": "Successfully logged out."})


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        allowed = {"first_name", "last_name", "job_title", "phone"}
        data = {k: v for k, v in request.data.items() if k in allowed}
        serializer = UserSerializer(request.user, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        log_audit(request.user, "profile.updated", "User", request.user.id, data, request.user.primary_organization, request)
        return Response(serializer.data)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data["current_password"]):
            return Response(
                {"error": True, "message": "Current password is incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])
        log_audit(request.user, "auth.password_changed", "User", request.user.id, {}, request.user.primary_organization, request)
        return Response({"detail": "Password updated successfully."})


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        payload = {
            "detail": "If an account exists for that email, a password reset token has been generated."
        }
        if user:
            token = secrets.token_urlsafe(32)
            PasswordResetRequest.objects.create(
                user=user,
                token=token,
                expires_at=timezone.now() + timedelta(hours=1),
            )
            log_audit(user, "auth.password_reset_requested", "User", user.id, {}, user.primary_organization, request)
            # Local dev convenience (no external email SMTP required)
            payload["dev_reset_token"] = token
        return Response(payload)


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = serializer.validated_data["token"]
        req_obj = PasswordResetRequest.objects.select_related("user").filter(
            token=token, used_at__isnull=True, expires_at__gt=timezone.now()
        ).first()
        if not req_obj:
            return Response(
                {"error": True, "message": "Invalid or expired reset token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = req_obj.user
        validate_password(serializer.validated_data["new_password"], user)
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        req_obj.used_at = timezone.now()
        req_obj.save(update_fields=["used_at"])
        log_audit(user, "auth.password_reset_completed", "User", user.id, {}, user.primary_organization, request)
        return Response({"detail": "Password has been reset. You can now sign in."})


class LoginHistoryView(generics.ListAPIView):
    serializer_class = LoginHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LoginHistory.objects.filter(user=self.request.user)


class UserViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    search_fields = ["email", "first_name", "last_name", "job_title"]
    filterset_fields = ["role", "is_active", "primary_organization"]
    ordering_fields = ["created_at", "email", "role"]

    def get_serializer_class(self):
        if self.action == "create":
            return UserAdminCreateSerializer
        return UserSerializer

    def get_queryset(self):
        qs = User.objects.select_related("primary_organization")
        if is_super_admin(self.request.user):
            return qs
        org_ids = get_user_organization_ids(self.request.user)
        return qs.filter(primary_organization_id__in=org_ids)

    def _require_admin(self):
        if user_role(self.request.user) not in ADMIN_ROLES:
            raise PermissionDenied("Only Administrators can manage users.")

    def perform_create(self, serializer):
        self._require_admin()
        role = serializer.validated_data.get("role")
        if role == SUPER_ADMIN and not is_super_admin(self.request.user):
            raise PermissionDenied("Only Super Administrators can assign the super_admin role.")
        org = serializer.validated_data.get("primary_organization") or self.request.user.primary_organization
        if not is_super_admin(self.request.user) and org and org.id not in get_user_organization_ids(self.request.user):
            raise PermissionDenied("Cannot create users outside your organization.")
        user = serializer.save(primary_organization=org)
        log_audit(self.request.user, "user.created", "User", user.id, {"email": user.email, "role": user.role}, org, self.request)

    def perform_update(self, serializer):
        self._require_admin()
        role = serializer.validated_data.get("role")
        if role == SUPER_ADMIN and not is_super_admin(self.request.user):
            raise PermissionDenied("Only Super Administrators can assign the super_admin role.")
        user = serializer.save()
        log_audit(
            self.request.user,
            "user.updated",
            "User",
            user.id,
            {"email": user.email, "role": user.role, "is_active": user.is_active},
            user.primary_organization,
            self.request,
        )

    @action(detail=True, methods=["post"])
    def toggle_active(self, request, pk=None):
        self._require_admin()
        target = self.get_object()
        if target.id == request.user.id:
            return Response(
                {"error": True, "message": "You cannot deactivate your own account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        target.is_active = not target.is_active
        target.save(update_fields=["is_active"])
        log_audit(
            request.user,
            "user.status_toggled",
            "User",
            target.id,
            {"is_active": target.is_active},
            target.primary_organization,
            request,
        )
        return Response(UserSerializer(target).data)
