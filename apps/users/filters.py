"""django-filter FilterSets for the Users API."""

from __future__ import annotations

import django_filters

from .models import User


class UserFilter(django_filters.FilterSet):
    role = django_filters.CharFilter(field_name="role", lookup_expr="iexact")
    is_active = django_filters.BooleanFilter()
    is_verified = django_filters.BooleanFilter()
    created_after = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="lte")
    search = django_filters.CharFilter(method="filter_search")

    class Meta:
        model = User
        fields = ("role", "is_active", "is_verified")

    def filter_search(self, qs, name, value):  # type: ignore[no-untyped-def]
        from django.db.models import Q

        return qs.filter(Q(email__icontains=value) | Q(full_name__icontains=value))
