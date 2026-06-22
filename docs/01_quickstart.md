# Quickstart

## Prerequisites

- Python **3.12** (use [pyenv](https://github.com/pyenv/pyenv) or the official installer)
- Git
- *(optional)* [`just`](https://github.com/casey/just) — cross-platform task runner

## 1. Setup

```bash
git clone <repo> bare-bones && cd bare-bones
python -m venv .venv
# Activate
#   Linux/macOS:  source .venv/bin/activate
#   Windows PS:   .venv\Scripts\Activate.ps1
#   Windows cmd:  .venv\Scripts\activate.bat

python scripts/setup.py             # install deps + .env + migrate + superuser
# python scripts/setup.py --seed    # also load seed users
```

What `setup.py` does:

1. Verifies Python ≥ 3.12.
2. Installs deps from `pyproject.toml` (`-e ".[dev,test]"`).
3. Copies `.env.example` → `.env` if missing.
4. Generates a strong `SECRET_KEY` if the placeholder is still there.
5. Runs `makemigrations` + `migrate`.
6. Creates a superuser (`ADMIN_EMAIL`/`ADMIN_PASSWORD` from env, default
   `admin@barebones.local` / `ChangeMeNow!2026`).

## 2. Run the dev server

```bash
python scripts/start.py
# or
python manage.py runserver
# or
just dev
```

## 3. Try it

```bash
# Health
curl http://localhost:8000/health/

# Register
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email":"a@b.c","password":"StrongPass!2026","full_name":"Alice"}'
# → check console for the verification email (token in URL)

# Verify
curl -X POST http://localhost:8000/api/v1/auth/verify-email/ \
  -H "Content-Type: application/json" \
  -d '{"uid":"...","token":"..."}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"a@b.c","password":"StrongPass!2026"}'
# → {"success": true, "data": {"access": "...", "refresh": "..."}}

# Me
curl http://localhost:8000/api/v1/users/me/ \
  -H "Authorization: Bearer <access_token>"
```

Or use **Swagger**: http://localhost:8000/api/schema/swagger/

## 4. Run the tests

```bash
python scripts/test.py
# or
just test
```

## Next

- [Architecture overview](02_architecture.md)
- [Add your first app](03_creating_apps.md)
