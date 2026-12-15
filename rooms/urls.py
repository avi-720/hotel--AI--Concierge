"""URL routing for rooms module."""

from django.urls import path
from . import views

urlpatterns = [
    path("", views.rooms_list_view, name="rooms_list"),
]
