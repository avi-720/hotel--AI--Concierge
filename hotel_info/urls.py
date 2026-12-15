"""URL routing for hotel_info."""

from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_view, name="hotel_home"),
]
