# Security

## Defaults shipped

| Concern | Built-in |
|---|---|
| Password hashing | Argon2 (primary), PBKDF2 fallback |
| Password validators | Length ≥ 12, complexity, common, numeric, similarity |
| JWT | simplejwt with **rotation + blacklist** |
| Brute force | `django-axes` — 5 fails per IP+user → lockout |
| Throttling | `login` 5/min, `register` 3/h, `reset` 3/h, `sensitive` 10/h, `user` 1000/h |
| CORS | Whitelist only (`CORS_ALLOWED_ORIGINS`) — **never `*`** |
| CSP | `default-src 'self'` + tightened directives |
| HSTS | `31_536_000s` + preload + subdomains (prod) |
| Cookies | `Secure` + `HttpOnly` + `SameSite=Lax` (prod) |
| Headers | `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff` |
| HTTPS redirect | `SECURE_SSL_REDIRECT` (prod) |
| Proxy-aware | `SECURE_PROXY_SSL_HEADER` set |
| File upload | Max 5 MB per request |
| Error leakage | `custom_exception_handler` strips internals in prod |
| Audit log | `UserActivity` records logins, reset, role changes, deactivations |
| Request tracing | `X-Request-ID` propagated to logs + responses |
| Secret management | `.env` + `django-environ`, fail-fast in prod if weak |
| Linting | `bandit` in pre-commit (Python security smells) |

## Production hard requirements

`config/settings/prod.py` **fails at import time** if any of:

- `SECRET_KEY` missing or < 50 chars
- `ALLOWED_HOSTS` empty or contains `*`
- `CORS_ALLOWED_ORIGINS` empty

## Email enumeration protection

- `POST /auth/password/reset/` **always** returns 200.
- `POST /auth/register/` returns 409 with code `EMAIL_ALREADY_EXISTS` —
  consider switching to "Always 200 + email both" if you're paranoid.

## What's NOT shipped (add if needed)

- 2FA / TOTP → `django-otp` + `django-two-factor-auth`
- OAuth2 social → `django-allauth`
- API keys (machine clients) → trivial custom auth class, see `docs/08_scaling.md`
- WAF / rate limiting at edge → Cloudflare / Caddy / Nginx
- Secrets vault → AWS SM, Vault, Doppler

## Deploy-time checks

```bash
python manage.py check --deploy --settings=config.settings.prod
```

CI runs this against a synthetic prod env to catch regressions.

## Reporting vulnerabilities

If you spot one in your fork, audit and patch. Bare Bones doesn't ship with a
disclosure process — adapt per project.
