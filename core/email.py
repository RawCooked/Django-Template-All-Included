"""
EmailService — central place to send templated emails.

Why a service?
--------------
* Single source of truth for ``from`` address, branding, defaults.
* Easy to wrap in ``@task`` once you introduce Celery (zero call-site change).
* Easy to mock in tests (patch ``EmailService.send``).

Templates live in ``core/email_templates/<name>.html`` (and ``.txt`` fallback).
"""

from __future__ import annotations

from typing import Any

import structlog
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

logger = structlog.get_logger("barebones.email")


class EmailService:
    """Static helper — no state, no DI complexity."""

    @staticmethod
    def send(
        *,
        to: str | list[str],
        subject: str,
        template: str,
        context: dict[str, Any] | None = None,
        from_email: str | None = None,
    ) -> int:
        """Render & send. Returns number of successfully delivered messages."""
        recipients = [to] if isinstance(to, str) else list(to)
        context = {**(context or {}), "frontend_url": settings.FRONTEND_URL}

        text_body = render_to_string(f"{template}.txt", context)
        html_body = render_to_string(f"{template}.html", context)

        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_body,
            from_email=from_email or settings.DEFAULT_FROM_EMAIL,
            to=recipients,
        )
        msg.attach_alternative(html_body, "text/html")

        sent = msg.send(fail_silently=False)
        logger.info("email.sent", template=template, recipients=recipients, sent=sent)
        return sent

    # ── Convenience wrappers (one method per email "type") ────────────
    @staticmethod
    def send_verification(*, user: Any, verify_url: str) -> int:
        return EmailService.send(
            to=user.email,
            subject="Verify your email",
            template="verification",
            context={"user": user, "verify_url": verify_url},
        )

    @staticmethod
    def send_password_reset(*, user: Any, reset_url: str) -> int:
        return EmailService.send(
            to=user.email,
            subject="Reset your password",
            template="password_reset",
            context={"user": user, "reset_url": reset_url},
        )

    @staticmethod
    def send_password_changed(*, user: Any) -> int:
        return EmailService.send(
            to=user.email,
            subject="Your password was changed",
            template="password_changed",
            context={"user": user},
        )
