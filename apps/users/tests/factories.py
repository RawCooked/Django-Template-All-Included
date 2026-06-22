"""Factory-boy factories for the users app."""

from __future__ import annotations

import factory
from django.contrib.auth import get_user_model

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
        django_get_or_create = ("email",)

    email = factory.Sequence(lambda n: f"user{n}@test.local")
    full_name = factory.Faker("name")
    role = "user"
    is_active = True
    is_verified = False
    is_staff = False

    @factory.post_generation
    def password(self, create: bool, extracted: str | None, **kwargs: object) -> None:
        password = extracted or "TestPass!2026"  # noqa: S105
        self.set_password(password)
        if create:
            self.save()
