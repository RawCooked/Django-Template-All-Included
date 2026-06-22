"""
End-to-end auth flow: register → verify → login → me → refresh → logout.
"""

from __future__ import annotations

from typing import Any

import pytest
from django.contrib.auth import get_user_model

from apps.authentication.tokens import email_verification_token, encode_uid

User = get_user_model()


@pytest.mark.django_db
def test_full_auth_flow(api_client: Any) -> None:
    # 1. Register
    r = api_client.post(
        "/api/v1/auth/register/",
        {"email": "e2e@x.com", "password": "StrongPass!2026", "full_name": "E2E"},
        format="json",
    )
    assert r.status_code == 201, r.data

    user = User.objects.get(email="e2e@x.com")
    assert not user.is_verified

    # 2. Verify email
    r = api_client.post(
        "/api/v1/auth/verify-email/",
        {"uid": encode_uid(user), "token": email_verification_token.make_token(user)},
        format="json",
    )
    assert r.status_code == 200, r.data

    # 3. Login
    r = api_client.post(
        "/api/v1/auth/login/",
        {"email": "e2e@x.com", "password": "StrongPass!2026"},
        format="json",
    )
    assert r.status_code == 200, r.data
    access = r.data["data"]["access"]
    refresh = r.data["data"]["refresh"]

    # 4. Me
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    r = api_client.get("/api/v1/users/me/")
    assert r.status_code == 200, r.data
    assert r.data["email"] == "e2e@x.com"

    # 5. Refresh
    r = api_client.post("/api/v1/auth/refresh/", {"refresh": refresh}, format="json")
    assert r.status_code == 200, r.data
    new_access = r.data["access"]
    new_refresh = r.data["refresh"]
    assert new_access != access

    # 6. Logout (blacklist new refresh)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {new_access}")
    r = api_client.post("/api/v1/auth/logout/", {"refresh": new_refresh}, format="json")
    assert r.status_code == 204


@pytest.mark.django_db
def test_health_and_ready(api_client: Any) -> None:
    api_client.credentials()  # anonymous
    assert api_client.get("/health/").status_code == 200
    assert api_client.get("/ready/").status_code in (200, 503)
