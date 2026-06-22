# Scaling

Bare Bones is sized for **100–200 active users** out of the box. The
architecture lets you scale by activating the right module at the right time.

## When to add what

| Symptom | Add | Cost (eng hours) |
|---|---|---|
| Slow blocking endpoints (email, IO) | Celery + Redis | 4–6 |
| Repeated expensive queries | Cache (Redis backend) | 1–2 |
| Need >1 web instance | Move sessions to Redis or stateless JWT (already JWT ✓) | 0 |
| 10k+ rows in admin / large lists | Use `CursorPagination` (already available) | 0 |
| Files >5 MB or many uploads | S3 storage backend | 2 |
| WebSockets / real-time | Django Channels + Redis | 6–10 |
| Multi-region | Read replicas + DB routing | 8+ |
| Microservices | Extract bounded contexts | 20+ per service |

## Redis + Celery (the most common upgrade)

### 1. Install
```bash
pip install celery[redis] django-redis
```

### 2. `config/settings/base.py`
```python
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": env("REDIS_URL"),
    }
}

CELERY_BROKER_URL = env("CELERY_BROKER_URL")
CELERY_RESULT_BACKEND = env("REDIS_URL")
CELERY_TASK_SERIALIZER = "json"
```

### 3. `config/celery.py`
```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.prod")
app = Celery("bare_bones")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
```

### 4. `config/__init__.py`
```python
from .celery import app as celery_app  # noqa
__all__ = ("celery_app",)
```

### 5. Your existing code keeps working

Because `core/tasks.py` exports a universal `@task` decorator:

```python
from core.tasks import task

@task
def send_welcome(user_id: int) -> None:
    ...

send_welcome.delay(user_id=42)  # works sync today, becomes Celery once broker is set
```

### 6. Run a worker
```bash
celery -A config worker -l info
```

## Docker (when ready to ship)

### `Dockerfile`
```dockerfile
FROM python:3.12-slim AS builder
WORKDIR /app
COPY pyproject.toml ./
RUN pip install --no-cache-dir --user --upgrade pip && \
    pip install --no-cache-dir --user -e ".[prod]"

FROM python:3.12-slim AS runtime
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH=/root/.local/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends libpq5 && rm -rf /var/lib/apt/lists/*
COPY --from=builder /root/.local /root/.local
COPY . .
RUN python manage.py collectstatic --noinput --settings=config.settings.prod
EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8000", "-w", "3"]
```

### `compose.yml`
```yaml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: barebones
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    volumes: [pgdata:/var/lib/postgresql/data]
  redis:
    image: redis:7-alpine
  web:
    build: .
    env_file: .env
    depends_on: [db, redis]
    ports: ["8000:8000"]
  worker:
    build: .
    command: celery -A config worker -l info
    env_file: .env
    depends_on: [db, redis]
volumes:
  pgdata:
```

## Multi-region / horizontal scaling

Already stateless thanks to JWT. Just:

- Put a load balancer in front
- Move cache + sessions to Redis (above)
- Use connection pooling (PgBouncer or RDS Proxy)
- Read replicas with Django DB router

## API keys (machine clients, AI agents)

Quick recipe (~30 LOC):

```python
# common/auth/api_key.py
class APIKeyAuthentication(BaseAuthentication):
    keyword = "Api-Key"
    def authenticate(self, request):
        ...  # look up hashed key in DB
```

Add to `REST_FRAMEWORK["DEFAULT_AUTHENTICATION_CLASSES"]`.

## When NOT to scale

- < 1000 req/min → SQLite + single Gunicorn worker still works.
- < 10 users → forget Celery, send emails sync.
- No real evidence of bottleneck → measure first (`django-silk`, Sentry perf,
  `EXPLAIN ANALYZE`).
