"""
Auth views — thin HTTP layer. All logic delegated to ``AuthService``.

Views are intentionally tiny: validate input → call service → wrap response.
"""

from __future__ import annotations

from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.serializers import UserReadSerializer
from common.responses import APIResponse

from .serializers import (
    LoginSerializer,
    LogoutSerializer,
    PasswordChangeSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetSerializer,
    RegisterSerializer,
    TokenPairSerializer,
    VerifyEmailSerializer,
)
from .services import AuthService
from .throttles import LoginThrottle, RegisterThrottle, ResetThrottle, SensitiveActionThrottle


def _client_ip(request: Request) -> str | None:
    # Honor X-Forwarded-For when behind a trusted proxy
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


@extend_schema(tags=["Auth"], request=RegisterSerializer, responses={201: UserReadSerializer})
class RegisterView(APIView):
    permission_classes = (permissions.AllowAny,)
    throttle_classes = (RegisterThrottle,)

    def post(self, request: Request) -> Response:
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = AuthService.register(**serializer.validated_data)
        return APIResponse.created(UserReadSerializer(user).data)


@extend_schema(tags=["Auth"], request=VerifyEmailSerializer, responses={200: None})
class VerifyEmailView(APIView):
    permission_classes = (permissions.AllowAny,)

    def post(self, request: Request) -> Response:
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AuthService.verify_email(uidb64=serializer.validated_data["uid"], token=serializer.validated_data["token"])
        return APIResponse.success({"detail": "Email verified."})


@extend_schema(tags=["Auth"], request=LoginSerializer, responses={200: TokenPairSerializer})
class LoginView(APIView):
    permission_classes = (permissions.AllowAny,)
    throttle_classes = (LoginThrottle,)

    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = AuthService.authenticate(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
            ip=_client_ip(request),
            user_agent=request.META.get("HTTP_USER_AGENT", ""),
        )
        return APIResponse.success(tokens)


@extend_schema(tags=["Auth"])
class RefreshView(TokenRefreshView):
    """Inherits SimpleJWT view. With ROTATE_REFRESH_TOKENS+BLACKLIST, refresh
    returns a NEW refresh token and invalidates the old one."""


@extend_schema(tags=["Auth"], request=LogoutSerializer, responses={204: None})
class LogoutView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request: Request) -> Response:
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AuthService.logout(refresh_token=serializer.validated_data["refresh"])
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(tags=["Auth"], request=PasswordResetSerializer, responses={200: None})
class PasswordResetView(APIView):
    permission_classes = (permissions.AllowAny,)
    throttle_classes = (ResetThrottle,)

    def post(self, request: Request) -> Response:
        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AuthService.request_password_reset(email=serializer.validated_data["email"])
        # Always 200 — no enumeration
        return APIResponse.success({"detail": "If that email exists, a reset link was sent."})


@extend_schema(tags=["Auth"], request=PasswordResetConfirmSerializer, responses={200: None})
class PasswordResetConfirmView(APIView):
    permission_classes = (permissions.AllowAny,)
    throttle_classes = (ResetThrottle,)

    def post(self, request: Request) -> Response:
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AuthService.confirm_password_reset(**serializer.validated_data)
        return APIResponse.success({"detail": "Password reset successfully."})


@extend_schema(tags=["Auth"], request=PasswordChangeSerializer, responses={200: None})
class PasswordChangeView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    throttle_classes = (SensitiveActionThrottle,)

    def post(self, request: Request) -> Response:
        serializer = PasswordChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AuthService.change_password(
            user=request.user,  # type: ignore[arg-type]
            old_password=serializer.validated_data["old_password"],
            new_password=serializer.validated_data["new_password"],
        )
        return APIResponse.success({"detail": "Password changed."})
