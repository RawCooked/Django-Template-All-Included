"""
Reusable field-level validators.

Keep validators **stateless and pure** — they should be safe to use both at
the model layer (``validators=[...]``) and at the serializer layer.
"""

from __future__ import annotations

import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

# E.164-ish: optional +, 8-15 digits
_PHONE_RE = re.compile(r"^\+?[0-9]{8,15}$")


def validate_phone(value: str) -> None:
    """Loose E.164 validation. Tighten per-project if needed (phonenumbers lib)."""
    if value and not _PHONE_RE.match(value):
        raise ValidationError(_("Enter a valid phone number (8-15 digits, optional leading +)."))


def validate_strong_password(value: str) -> None:
    """
    Additional structural rules on top of Django's built-in validators.

    Enforces: ≥1 lowercase, ≥1 uppercase, ≥1 digit, ≥1 symbol.
    Length is checked by ``MinimumLengthValidator`` in settings.
    """
    errors: list[str] = []
    if not re.search(r"[a-z]", value):
        errors.append(_("at least one lowercase letter"))
    if not re.search(r"[A-Z]", value):
        errors.append(_("at least one uppercase letter"))
    if not re.search(r"\d", value):
        errors.append(_("at least one digit"))
    if not re.search(r"[^A-Za-z0-9]", value):
        errors.append(_("at least one symbol"))
    if errors:
        raise ValidationError(_("Password must include: %(items)s.") % {"items": ", ".join(errors)})
