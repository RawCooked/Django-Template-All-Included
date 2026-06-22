"""
One-shot token generators — email verification, password reset.

Implementation note
-------------------
We reuse Django's built-in ``PasswordResetTokenGenerator`` which already gives
us HMAC-signed, timestamped, single-use tokens (invalidated when password
hash or login timestamp changes). Wrapping it lets us version & swap impl
without touching call sites.
"""

from __future__ import annotations

from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from apps.users.models import User


class EmailVerificationTokenGenerator(PasswordResetTokenGenerator):
    """Token tied to ``is_verified`` so it invalidates once used."""

    def _make_hash_value(self, user: User, timestamp: int) -> str:
        return f"{user.pk}{user.is_verified}{timestamp}"


email_verification_token = EmailVerificationTokenGenerator()
password_reset_token = PasswordResetTokenGenerator()


def encode_uid(user: User) -> str:
    return urlsafe_base64_encode(force_bytes(user.pk))


def decode_uid(uidb64: str) -> str:
    return force_str(urlsafe_base64_decode(uidb64))
