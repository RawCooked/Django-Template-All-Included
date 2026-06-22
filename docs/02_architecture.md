# Architecture

## Folder layout

```
bare_bones/
├── config/           # Django wiring (settings split, urls, asgi/wsgi)
├── apps/             # Domain apps (business logic)
│   ├── users/        # Custom User + profile
│   └── authentication/
├── common/           # Cross-app infrastructure (models, exceptions, perms, …)
├── core/             # Cross-cutting concerns (logging, email, cache, tasks, monitoring)
├── api/              # API versioning & routing
│   └── v1/
├── scripts/          # DX automation
├── tests/            # Cross-app integration tests + conftest
├── docs/             # You are here
└── manage.py
```

## Layer responsibilities

| Layer | Contains | Does NOT contain |
|---|---|---|
| `apps/<x>/views.py` | HTTP I/O, validation, calls services | Business logic, raw queries |
| `apps/<x>/services.py` | Business logic, transactions, side-effects | HTTP, sérialisation |
| `apps/<x>/models.py` | Schema, simple instance helpers | Cross-model logic |
| `apps/<x>/selectors.py` | Complex read queries | Mutations |
| `apps/<x>/serializers.py` | Validation + shape | Business logic |
| `common/` | Shared infra usable by ≥ 2 apps | Domain-specific code |
| `core/` | Technical infra (logs, cache, email) | Domain code |
| `config/` | Wiring | App code |

## Why no Repository pattern?

Django QuerySets are already a repository (lazy, chainable, swappable). Adding
a hand-written repo layer doubles the surface for zero gain in 99% of cases.

When complexity warrants it, split:
- **selectors.py** — read-only complex queries (joins, annotations).
- **services.py** — write operations with transactions.

## Request lifecycle

```
HTTP request
  → SecurityMiddleware (HTTPS, HSTS, etc.)
  → WhiteNoise (static)
  → CORS
  → Sessions / CSRF / Auth
  → CSP
  → RequestIDMiddleware (bind UUID to logs + response header)
  → ResponseTimeMiddleware (X-Response-Time header)
  → Axes (brute force lockout)
  → URL dispatcher → DRF view
      → permission_classes
      → throttle_classes
      → serializer.is_valid()
      → call into service
      → APIResponse.success() / DRF Response
  → custom_exception_handler (wraps any error in envelope)
  → response back with X-Request-ID
```

## API response envelope

**Success**
```json
{"success": true, "data": {...}, "meta": {...}}
```

**Error** (auto, via `common.exceptions.custom_exception_handler`)
```json
{
  "success": false,
  "error": {
    "code": "EMAIL_ALREADY_EXISTS",
    "message": "Email already registered.",
    "details": null,
    "request_id": "a1b2c3..."
  }
}
```

Stable error codes live in `common/enums.py:ErrorCode`. Front-ends should
pattern-match on `code`, never on `message`.

## Auth model

- **JWT** via `simplejwt`. Access 15 min, refresh 7 d, rotation + blacklist on.
- **Email-as-username** custom `User` (cannot be changed once data exists).
- **Brute force**: `django-axes` locks the IP+user pair after 5 fails.
- **Throttling**: per-scope (`login`, `register`, `reset`, `sensitive`).
- **Email verification**: required before login (toggle in `AuthService.authenticate`).

## Settings split

| Module | Use |
|---|---|
| `config.settings.base` | Shared, deterministic |
| `config.settings.dev`  | SQLite, permissive CORS, console email |
| `config.settings.test` | In-memory DB, fast hashers, no migrations |
| `config.settings.prod` | Postgres, HTTPS, SMTP, strict, Sentry-ready, **fail-fast** validation |

Pick via `DJANGO_SETTINGS_MODULE` env var or `--settings=` flag.

## Why no Docker yet?

Per design — zero friction for local dev. See [scaling](08_scaling.md) for the
Docker / Compose / Redis / Celery upgrade path.
