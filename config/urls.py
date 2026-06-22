"""
Root URL conf.

* /admin/                — Django admin (mini back-office out of the box)
* /api/v1/...            — Versioned REST API
* /api/schema/           — OpenAPI 3.1 spec (drf-spectacular)
* /api/schema/swagger/   — Swagger UI
* /api/schema/redoc/     — Redoc UI
* /health/, /ready/      — orchestrator probes
"""

from __future__ import annotations

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

from core.monitoring import HealthView, ReadyView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("api.v1.urls")),
    # OpenAPI
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/schema/swagger/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger"),
    path("api/schema/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    # Probes
    path("health/", HealthView.as_view(), name="health"),
    path("ready/", ReadyView.as_view(), name="ready"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    try:
        import debug_toolbar  # noqa: F401

        urlpatterns += [path("__debug__/", include("debug_toolbar.urls"))]
    except ImportError:
        pass

# Admin branding
admin.site.site_header = "Bare Bones Admin"
admin.site.site_title = "Bare Bones"
admin.site.index_title = "Welcome"
