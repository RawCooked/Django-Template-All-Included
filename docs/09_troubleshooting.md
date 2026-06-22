# Troubleshooting

## "AUTH_USER_MODEL refers to model 'users.User' that has not been installed"

`apps.users` is missing from `INSTALLED_APPS`. Make sure `LOCAL_APPS` in
`config/settings/base.py` includes `"apps.users"`.

## "Manager isn't available; 'auth.User' has been swapped"

You imported Django's default `User`. Always use
`django.contrib.auth.get_user_model()` or `settings.AUTH_USER_MODEL`.

## Migrations: "no changes detected" but model is there

The app's `apps.py` `name` doesn't match the package path. Should be
`name = "apps.<name>"`. The `create_app.py` script sets it correctly.

## "TemplateDoesNotExist: verification.html"

`TEMPLATES["DIRS"]` must point to `core/email_templates`. It already does
in `base.py`. Check you didn't rename the folder.

## Login returns 403 EMAIL_NOT_VERIFIED

By design. Either:
- Verify the email (POST `/api/v1/auth/verify-email/` with the token from the
  email console output), OR
- Toggle off in `apps/authentication/services.py` (`AuthService.authenticate`,
  comment the `if not user.is_verified: raise EmailNotVerifiedError()`).

## All test POSTs return 403

CSRF. In tests use `APIClient` (which is CSRF-exempt) or `force_authenticate`.
Don't hit views via `requests`.

## "django.db.utils.OperationalError: no such table"

You added a model but forgot to migrate.
```bash
python manage.py makemigrations <app>
python manage.py migrate
```

## ruff complains about migrations / generated code

Already exempted via `[tool.ruff.lint.per-file-ignores]`. If a new directory
should be ignored, add it.

## CORS error in browser

Add your front-end origin to `CORS_ALLOWED_ORIGINS` in `.env`.

## "RuntimeError: Model class ... doesn't declare an explicit app_label"

You imported a model before Django finished setting up. Move the import
inside a function or inside `AppConfig.ready`.

## Mypy complains about Django internals

Already handled with `django-stubs`. If you hit a stubborn case, add `# type: ignore[code]` with the specific code.

## Setup script can't create superuser

Check `ADMIN_EMAIL` & `ADMIN_PASSWORD` env vars don't contain shell-special
chars. Or run interactively: `python manage.py createsuperuser`.

## Pre-commit blocks my commit

That's working as intended. Run `just lint` to see all issues, `just fmt` to
auto-fix style.

## Debug toolbar not showing

It only loads if installed (`pip install django-debug-toolbar`) AND
`INTERNAL_IPS` matches your client IP. In Docker that means
`INTERNAL_IPS = ["172.17.0.1"]` or similar — debug locally instead.

## Anything else

- `python manage.py check` — Django's general health
- `python manage.py shell_plus` — live introspection (if `django-extensions`
  is installed)
- Read the structlog output — every log line includes the request_id
