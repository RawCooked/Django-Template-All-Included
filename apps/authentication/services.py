"""
AuthService — all auth business logic.

Views call into here. Tests target this module directly (cheap, no HTTP layer).
"""

from __future__ import annotations

import structlog
from django.conf import settings
from django.db import transaction
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User, UserActivity
from apps.users.services import UserService
from common.exceptions import (
    EmailAlreadyExistsError,
    EmailNotVerifiedError,
    InvalidCredentialsError,
    InvalidTokenError,
    UserInactiveError,
)
from core.email import EmailService

from .tokens import (
    decode_uid,
    email_verification_token,
    encode_uid,
    password_reset_token,
)

logger = structlog.get_logger("barebones.auth")


def _build_url(path_template: str, uid: str, token: str) -> str:
    """Builds an absolute front-end URL like https://app.com/auth/verify/<uid>/<token>/."""
    base = settings.FRONTEND_URL.rstrip("/")
    return f"{base}{path_template.format(uid=uid, token=token)}"


class AuthService:
    # ── Registration ─────────────────────────────────────────
    @staticmethod
    @transaction.atomic
    def register(*, email: str, password: str, full_name: str = "") -> User:
        email = email.strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise EmailAlreadyExistsError()

        user = User.objects.create_user(email=email, password=password, full_name=full_name)
        AuthService.send_verification_email(user=user)
        logger.info("auth.registered", user_id=user.id)
        return user

    # ── Email verification ───────────────────────────────────
    @staticmethod
    def send_verification_email(*, user: User) -> None:
        uid = encode_uid(user)
        token = email_verification_token.make_token(user)
        verify_url = _build_url("/auth/verify-email/{uid}/{token}/", uid, token)
        EmailService.send_verification(user=user, verify_url=verify_url)

    @staticmethod
    @transaction.atomic
    def verify_email(*, uidb64: str, token: str) -> User:
        try:
            user = User.objects.get(pk=decode_uid(uidb64))
        except (User.DoesNotExist, ValueError, TypeError) as exc:
            raise InvalidTokenError() from exc

        if not email_verification_token.check_token(user, token):
            raise InvalidTokenError()

        if not user.is_verified:
            user.is_verified = True
            user.save(update_fields=["is_verified"])
            UserActivity.objects.create(user=user, action=UserActivity.Action.EMAIL_VERIFIED)
        return user

    # ── Login / logout ───────────────────────────────────────
    @staticmethod
    def authenticate(*, email: str, password: str, ip: str | None = None, user_agent: str = "") -> dict[str, str]:
        try:
            user = User.objects.get(email__iexact=email.strip().lower())
        except User.DoesNotExist as exc:
            raise InvalidCredentialsError() from exc

        if not user.check_password(password):
            UserActivity.objects.create(
                user=user, action=UserActivity.Action.LOGIN_FAILED, ip_address=ip,
            )
            raise InvalidCredentialsError()

        if not user.is_active:
            raise UserInactiveError()

        # Optional: require email verification before login.
        # Comment out if your product allows unverified login (e.g. trial UX).
        if not user.is_verified:
            raise EmailNotVerifiedError()

        UserService.record_login(user=user, ip=ip, user_agent=user_agent)
        return AuthService.issue_tokens(user)

    @staticmethod
    def issue_tokens(user: User) -> dict[str, str]:
        refresh = RefreshToken.for_user(user)
        # Add custom claims
        refresh["email"] = user.email
        refresh["role"] = user.role
        refresh["is_verified"] = user.is_verified
        return {"refresh": str(refresh), "access": str(refresh.access_token)}

    @staticmethod
    def logout(*, refresh_token: str) -> None:
        try:
            RefreshToken(refresh_token).blacklist()
        except Exception as exc:  # noqa: BLE001
            raise InvalidTokenError() from exc

    # ── Password reset ───────────────────────────────────────
    @staticmethod
    def request_password_reset(*, email: str) -> None:
        """
        Always returns success — never reveal if an email exists (enumeration).
        """
        email = email.strip().lower()
        user = User.objects.filter(email__iexact=email).first()
        if user and user.is_active:
            uid = encode_uid(user)
            token = password_reset_token.make_token(user)
            reset_url = _build_url("/auth/password/reset/{uid}/{token}/", uid, token)
            EmailService.send_password_reset(user=user, reset_url=reset_url)
            UserActivity.objects.create(user=user, action=UserActivity.Action.PASSWORD_RESET_REQUESTED)
            logger.info("auth.reset_requested", user_id=user.id)
        else:
            logger.info("auth.reset_requested_unknown", email=email)

    @staticmethod
    @transaction.atomic
    def confirm_password_reset(*, uidb64: str, token: str, new_password: str) -> User:
        try:
            user = User.objects.get(pk=decode_uid(uidb64))
        except (User.DoesNotExist, ValueError, TypeError) as exc:
            raise InvalidTokenError() from exc

        if not password_reset_token.check_token(user, token):
            raise InvalidTokenError()

        user.set_password(new_password)
        user.save(update_fields=["password"])
        UserActivity.objects.create(user=user, action=UserActivity.Action.PASSWORD_RESET_CONFIRMED)
        EmailService.send_password_changed(user=user)
        logger.info("auth.password_reset", user_id=user.id)
        return user

    # ── Change password (authenticated) ──────────────────────
    @staticmethod
    @transaction.atomic
    def change_password(*, user: User, old_password: str, new_password: str) -> None:
        if not user.check_password(old_password):
            raise InvalidCredentialsError()
        user.set_password(new_password)
        user.save(update_fields=["password"])
        UserActivity.objects.create(user=user, action=UserActivity.Action.PASSWORD_CHANGED)
        EmailService.send_password_changed(user=user)
        logger.info("auth.password_changed", user_id=user.id)
