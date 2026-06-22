"""Tests for password reset & change."""

from __future__ import annotations

from typing import Any

import pytest
from django.core import mail

from apps.authentication.tokens import encode_uid, password_reset_token
from apps.users.tests.factories import UserFactory


@pytest.mark.django_db
class TestPasswordReset:
    def test_request_does_not_leak_existence(self, api_client: Any) -> None:
        r1 = api_client.post("/api/v1/auth/password/reset/", {"email": "nobody@x.com"}, format="json")
        assert r1.status_code == 200
        assert len(mail.outbox) == 0  # no email for unknown

        user = UserFactory(is_verified=True)
        r2 = api_client.post("/api/v1/auth/password/reset/", {"email": user.email}, format="json")
        assert r2.status_code == 200
        assert len(mail.outbox) == 1

    def test_confirm_sets_new_password(self, api_client: Any) -> None:
        user = UserFactory(is_verified=True, password="OldPass!2026")
        uid = encode_uid(user)
        token = password_reset_token.make_token(user)
        resp = api_client.post(
            "/api/v1/auth/password/reset/confirm/",
            {"uid": uid, "token": token, "new_password": "BrandNewPass!2026"},
            format="json",
        )
        assert resp.status_code == 200, resp.data
        user.refresh_from_db()
        assert user.check_password("BrandNewPass!2026")

    def test_confirm_with_bad_token(self, api_client: Any) -> None:
        user = UserFactory(is_verified=True)
        resp = api_client.post(
            "/api/v1/auth/password/reset/confirm/",
            {"uid": encode_uid(user), "token": "bad", "new_password": "BrandNewPass!2026"},
            format="json",
        )
        assert resp.status_code == 400
        assert resp.data["error"]["code"] == "INVALID_TOKEN"


@pytest.mark.django_db
class TestPasswordChange:
    URL = "/api/v1/auth/password/change/"

    def test_change_requires_auth(self, api_client: Any) -> None:
        assert api_client.post(self.URL, {}, format="json").status_code == 401

    def test_change_with_correct_old_password(self, api_client: Any) -> None:
        user = UserFactory(is_verified=True, password="OldPass!2026")
        api_client.force_authenticate(user=user)
        resp = api_client.post(
            self.URL,
            {"old_password": "OldPass!2026", "new_password": "NewerPass!2026"},
            format="json",
        )
        assert resp.status_code == 200, resp.data
        user.refresh_from_db()
        assert user.check_password("NewerPass!2026")

    def test_change_with_wrong_old_password(self, api_client: Any) -> None:
        user = UserFactory(is_verified=True, password="OldPass!2026")
        api_client.force_authenticate(user=user)
        resp = api_client.post(
            self.URL,
            {"old_password": "WRONG", "new_password": "NewerPass!2026"},
            format="json",
        )
        assert resp.status_code == 401
        assert resp.data["error"]["code"] == "INVALID_CREDENTIALS"
