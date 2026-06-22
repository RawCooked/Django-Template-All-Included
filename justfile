# Bare Bones — task runner
# Install just: https://github.com/casey/just
# All recipes are cross-platform.

set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]

# Default — show available recipes
default:
    @just --list

# ── Setup & dev ──────────────────────────────────────────────
# One-shot project setup
setup:
    python scripts/setup.py

# Setup + seed dev data
setup-seed:
    python scripts/setup.py --seed

# Run dev server on 0.0.0.0:8000
dev:
    python scripts/start.py

# Open Django shell (shell_plus if available)
shell:
    python manage.py shell

# ── Database ─────────────────────────────────────────────────
# makemigrations + migrate
migrate:
    python manage.py makemigrations
    python manage.py migrate

# Drop & re-migrate (--hard removes SQLite file)
reset-db:
    python scripts/reset_db.py --hard

# Seed dev users
seed:
    python scripts/seed.py

# Switch DATABASE_URL
db-sqlite:
    python scripts/switch_db.py sqlite
db-postgres:
    python scripts/switch_db.py postgres

# ── Apps ─────────────────────────────────────────────────────
# Create a new Django app: just app blog
app NAME:
    python scripts/create_app.py {{NAME}}

# ── Quality ──────────────────────────────────────────────────
# Lint + format check + type check + security
lint:
    python scripts/lint.py

# Format codebase
fmt:
    python -m ruff format .
    python -m ruff check --fix .

# Run all tests with coverage
test *ARGS:
    python scripts/test.py {{ARGS}}

# Django deploy checks (run before shipping)
check-deploy:
    python manage.py check --deploy --settings=config.settings.prod

# ── Superuser ────────────────────────────────────────────────
superuser:
    python manage.py createsuperuser
