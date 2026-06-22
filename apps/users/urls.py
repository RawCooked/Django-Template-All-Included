"""URLs for the users app — mounted under /api/v1/users/."""

from __future__ import annotations

from django.urls import path

from . import views

app_name = "users"

urlpatterns = [
    path("me/", views.MeView.as_view(), name="me"),
    path("me/activities/", views.MyActivitiesView.as_view(), name="me-activities"),
    path("", views.UserListView.as_view(), name="list"),
    path("<int:id>/", views.UserDetailView.as_view(), name="detail"),
]
