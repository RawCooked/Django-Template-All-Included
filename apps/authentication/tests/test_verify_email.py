"""Tests for email verification."""

from __future__ import annotations

from typing import Any

import pytest

from apps.authentication.tokens import email_verification_token, encode_uid
from apps.users.tests.factories import UserFactory


@pytest.mark.django_db
class TestVerifyEmail:
    URL = "/api/v1/auth/verify-email/"

    def test_verify_flips_flag(self, api_client: Any) -> None:
        user = UserFactory(is_verified=False)
        uid = encode_uid(user)
        token = email_verification_token.make_token(user)
        resp = api_client.post(self.URL, {"uid": uid, "token": token}, format="json")
        assert resp.status_code == 200, resp.data
        user.refresh_from_db()
        assert user.is_verified

    def test_verify_with_bad_token(self, api_client: Any) -> None:
        user = UserFactory(is_verified=False)
        resp = api_client.post(self.URL, {"uid": encode_uid(user), "token": "x"}, format="json")
        assert resp.status_code == 400
        assert resp.data["error"]["code"] == "INVALID_TOKEN"
