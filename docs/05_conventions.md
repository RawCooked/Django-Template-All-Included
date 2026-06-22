# Conventions

## Naming

| Item | Convention | Example |
|---|---|---|
| Model | `PascalCase` singular | `User`, not `Users` |
| App | `snake_case` plural | `apps.users`, `apps.posts` |
| File | `snake_case.py` | `services.py` |
| URL path | `kebab-case` | `/api/v1/password-reset/` |
| Variable / fn | `snake_case` | `compute_total()` |
| Constant | `UPPER_SNAKE_CASE` | `DEFAULT_TTL` |
| Choices | `TextChoices` enum | `Role.ADMIN = "admin", "Admin"` |
| Test | `test_<behavior>()` | `test_register_rejects_duplicate_email` |

## Typing

- Type hints **everywhere** except migrations & 3rd-party shims.
- `mypy --strict` on `apps/`, `common/`, `core/`, `config/`.
- Tests, migrations, and scripts are excluded (pragmatism).
- Use `from __future__ import annotations` at the top of every file (PEP 563).
- DTOs: `dataclass` (internal) or `pydantic` (external boundaries).
  Never use them in place of Django models.

## Imports

Ruff/isort grouping:
1. stdlib
2. third-party
3. first-party (`apps`, `common`, `core`)
4. relative

```python
from __future__ import annotations

import os
from pathlib import Path

import structlog
from django.db import transaction

from common.exceptions import EmailAlreadyExistsError
from core.email import EmailService

from .models import User
```

## Commits — Conventional Commits

```
feat(users): add email verification flow
fix(auth): handle expired refresh token gracefully
chore(deps): bump djangorestframework to 3.15.2
docs(scaling): add Redis migration guide
refactor(common): extract envelope helper
test(auth): cover invalid token edge case
```

Types: `feat`, `fix`, `refactor`, `chore`, `docs`, `test`, `perf`, `style`, `build`, `ci`.

## View ≠ Service ≠ Serializer

```python
# View — thin
class RegisterView(APIView):
    permission_classes = (AllowAny,)
    throttle_classes = (RegisterThrottle,)

    def post(self, request: Request) -> Response:
        s = RegisterSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        user = AuthService.register(**s.validated_data)
        return APIResponse.created(UserReadSerializer(user).data)

# Service — fat
class AuthService:
    @staticmethod
    @transaction.atomic
    def register(*, email: str, password: str, full_name: str = "") -> User:
        ...

# Serializer — validation only
class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(min_length=12)
    full_name = serializers.CharField(required=False, default="")

    def validate_password(self, value: str) -> str:
        validate_strong_password(value)
        return value
```

## Logging

```python
import structlog
logger = structlog.get_logger("barebones.users")

logger.info("user.registered", user_id=user.id, source="api")
```

- Event names: `domain.action` (dot-separated, lowercase).
- Pass kwargs as structured data; never f-string into the message.
- Avoid logging passwords, tokens, full user objects.

## When in doubt

- Reuse > create
- Compose > inherit
- Explicit > implicit
- Boring > clever
