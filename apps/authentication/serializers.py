"""
Auth serializers — input validation only. No business logic.
"""

from __future__ import annotations

from django.contrib.auth.password_validation import validate_password as django_validate_password
from rest_framework import serializers

from common.validators import validate_strong_password


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, min_length=12, max_length=128)
    full_name = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")

    def validate_password(self, value: str) -> str:
        django_validate_password(value)
        validate_strong_password(value)
        return value


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True)


class TokenPairSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()


class RefreshSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class VerifyEmailSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()


class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=12, max_length=128)

    def validate_new_password(self, value: str) -> str:
        django_validate_password(value)
        validate_strong_password(value)
        return value


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=12, max_length=128)

    def validate_new_password(self, value: str) -> str:
        django_validate_password(value)
        validate_strong_password(value)
        return value
