"""Tests for the registration flow."""

from __future__ import annotations

from typing import Any

import pytest
from django.contrib.auth import get_user_model
from django.core import mail

User = get_user_model()
URL = "/api/v1/auth/register/"


@pytest.mark.django_db
class TestRegister:
    def test_register_creates_user_and_sends_email(self, api_client: Any) -> None:
        resp = api_client.post(
            URL,
            {"email": "newbie@x.com", "password": "StrongPass!2026", "full_name": "New User"},
            format="json",
        )
        assert resp.status_code == 201, resp.data
        assert User.objects.filter(email="newbie@x.com").exists()
        assert len(mail.outbox) == 1
        assert "Verify" in mail.outbox[0].subject

    def test_register_rejects_weak_password(self, api_client: Any) -> None:
        resp = api_client.post(
            URL, {"email": "x@y.com", "password": "weak"}, format="json"
        )
        assert resp.status_code == 400

    def test_register_rejects_duplicate_email(self, api_client: Any, verified_user: Any) -> None:
        resp = api_client.post(
            URL,
            {"email": verified_user.email, "password": "StrongPass!2026"},
            format="json",
        )
        assert resp.status_code == 409
        assert resp.data["error"]["code"] == "EMAIL_ALREADY_EXISTS"
