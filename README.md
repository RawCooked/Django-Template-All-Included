# Bare Bones

A production-first, reusable **Django backend starter**. Drop-in foundation for
web, mobile, AI, and SaaS projects — zero ceremony, batteries included.

> Designed to become *your* reference backend. Clone it, run one script, ship.

## Highlights

- Django 5.1 + DRF + JWT (rotation + blacklist) out of the box
- Email-as-username custom `User` model from day 1 (no migration trap)
- Standardized API envelope + stable error codes
- Production-grade security defaults (CSP, HSTS, axes, throttling, Argon2)
- structlog JSON logging + Request-ID tracing
- Modular settings (`dev` / `test` / `prod`) with `.env`
- Health & Ready probes for any orchestrator
- OpenAPI 3.1 + Swagger + Redoc auto-generated
- `pytest` + `factory-boy` + coverage, ready to run
- DX scripts: `setup`, `start`, `create_app`, `reset_db`, `seed`, `lint`, `test`
- `justfile` cross-platform task runner

## Quickstart (< 2 minutes)

```bash
# 1. Clone & enter
git clone <your-fork> bare-bones && cd bare-bones

# 2. Create a virtualenv (recommended)
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate

# 3. One-shot setup (installs deps, migrates, creates admin)
python scripts/setup.py
# …or with seed data:
python scripts/setup.py --seed

# 4. Run
python scripts/start.py
```

Open:

- Admin   → http://localhost:8000/admin/   (admin@barebones.local / ChangeMeNow!2026)
- Swagger → http://localhost:8000/api/schema/swagger/
- Health  → http://localhost:8000/health/

## With `just`

```bash
just              # list all recipes
just setup        # install + migrate + superuser
just dev          # run dev server
just test         # pytest + coverage
just lint         # ruff + mypy + bandit
just app blog     # scaffold a new Django app
just reset-db     # drop & re-migrate
```

## Documentation

| Doc | What |
|---|---|
| [docs/01_quickstart.md](docs/01_quickstart.md) | Detailed setup walkthrough |
| [docs/02_architecture.md](docs/02_architecture.md) | Folder layout & responsibility per layer |
| [docs/03_creating_apps.md](docs/03_creating_apps.md) | How to add a new domain app |
| [docs/04_scripts.md](docs/04_scripts.md) | All automation scripts |
| [docs/05_conventions.md](docs/05_conventions.md) | Naming, typing, commits |
| [docs/06_security.md](docs/06_security.md) | Security posture & checklist |
| [docs/07_deployment.md](docs/07_deployment.md) | Going to production |
| [docs/08_scaling.md](docs/08_scaling.md) | Redis, Celery, Docker, when & how |
| [docs/09_troubleshooting.md](docs/09_troubleshooting.md) | Common errors & fixes |

## License

MIT
