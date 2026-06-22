# Deployment

This guide covers shipping to any modern PaaS or VM (Render, Fly.io, Railway,
Heroku, DigitalOcean, AWS EC2, …).

## 1. Provision

- **Postgres 15+**
- **(optional) Redis 7+** — only if you wire Celery or cache
- **Domain + TLS** (Let's Encrypt / Cloudflare / your provider)

## 2. Environment variables (minimum)

```env
DJANGO_SETTINGS_MODULE=config.settings.prod
SECRET_KEY=<64-char urlsafe>
DEBUG=False
ALLOWED_HOSTS=api.yourapp.com
CORS_ALLOWED_ORIGINS=https://yourapp.com
CSRF_TRUSTED_ORIGINS=https://yourapp.com
DATABASE_URL=postgres://user:pwd@host:5432/db

EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=...
EMAIL_PORT=587
EMAIL_HOST_USER=...
EMAIL_HOST_PASSWORD=...
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL=no-reply@yourapp.com
FRONTEND_URL=https://yourapp.com

JWT_ALGORITHM=RS256
JWT_SIGNING_KEY=<RSA private PEM>
JWT_VERIFYING_KEY=<RSA public PEM>

SENTRY_DSN=https://...@sentry.io/...
SECURE_SSL_REDIRECT=True
LOG_LEVEL=INFO
```

> **Generate keys**
> ```bash
> python -c "import secrets; print(secrets.token_urlsafe(64))"     # SECRET_KEY
> openssl genrsa -out jwt.pem 4096                                 # JWT private
> openssl rsa -in jwt.pem -pubout -out jwt.pub.pem                 # JWT public
> ```

## 3. Run

```bash
pip install -e ".[prod]"
python manage.py collectstatic --noinput
python manage.py migrate --noinput
gunicorn config.wsgi:application -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000 -w 3
```

## 4. Probes

Point your orchestrator at:
- **Liveness** → `GET /health/`
- **Readiness** → `GET /ready/`

## 5. Pre-flight (do this BEFORE shipping)

```bash
python manage.py check --deploy --settings=config.settings.prod
# Should exit 0 with no warnings.
```

If it warns, fix and re-run.

## 6. Behind a proxy / load balancer

Already wired in `prod.py`:
```python
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
```

`X-Forwarded-For` is honored by `_client_ip()` in the auth views.

## 7. Observability checklist

- [ ] `SENTRY_DSN` set
- [ ] Log aggregator pulls JSON logs (Loki / Datadog / CloudWatch)
- [ ] `X-Request-ID` propagated end-to-end (from edge → backend → workers)
- [ ] Uptime monitor hits `/ready/`
- [ ] Error rate alert wired

## 8. Database migrations on deploy

Run `migrate` BEFORE swapping traffic to the new release:

```
prepare → migrate → release → traffic switch
```

Never deploy migrations and code as a single atomic step on a multi-instance
fleet — a half-old / half-new fleet hitting a half-migrated DB is the
single biggest source of prod outages.

## 9. Docker?

Not shipped by default. See [scaling](08_scaling.md) for the recipe.
