"""URL routing for bookings module."""

from django.urls import path
from . import views

urlpatterns = [
    path("", views.bookings_page_view, name="bookings_page"),
]
