# Adding a new app

## The one-line way

```bash
python scripts/create_app.py blog       # or: just app blog
```

What it does:

1. Creates `apps/blog/` with the full Bare Bones layout (models, serializers,
   views, urls, services, permissions, admin, tests, README).
2. Sets `AppConfig.name = "apps.blog"`.
3. Appends `"apps.blog"` to `LOCAL_APPS` in `config/settings/base.py`.
4. Mounts the app's `urls.py` at `/api/v1/blog/` in `api/v1/urls.py`.
5. Runs `makemigrations` (empty initial migration).

## Then…

1. Define your models in `apps/blog/models.py`.
2. Add serializers, services, views.
3. Wire URL patterns in `apps/blog/urls.py`.
4. Run `python manage.py makemigrations blog && python manage.py migrate`.
5. Write tests in `apps/blog/tests/`.

## Reference structure (mirrors `apps/users/`)

```
apps/blog/
├── __init__.py
├── apps.py              # AppConfig
├── models.py            # Django models
├── managers.py          # (opt) custom Manager / QuerySet
├── admin.py             # Django admin
├── serializers.py       # DRF serializers (read vs write)
├── views.py             # APIView / GenericAPIView / ViewSets
├── urls.py              # url patterns
├── permissions.py       # IsOwner, IsAuthor, …
├── filters.py           # (opt) django-filter FilterSets
├── services.py          # Business logic
├── selectors.py         # (opt) complex read queries
├── signals.py           # (opt) post_save listeners
├── tests/
│   ├── factories.py
│   ├── test_models.py
│   ├── test_views.py
│   └── test_services.py
└── migrations/
```

## Conventions to follow

- Views: stay thin. No business logic. Always delegate to services.
- Services: keyword-only args, fully typed, atomic transactions.
- Serializers: validation + shape only.
- Permissions: compose existing classes from `common/permissions.py` first.
- Tests: factories, golden path + 2-3 edge cases, ≥ 80% coverage on services
  and views.

## Anti-patterns

- Mixing business logic into serializers
- Cross-app FK imports without `settings.AUTH_USER_MODEL`
- Forgetting `select_related`/`prefetch_related` → N+1
- Hard-coding URLs instead of `reverse("appname:route")`
