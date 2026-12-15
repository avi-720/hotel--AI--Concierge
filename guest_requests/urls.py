"""URL routing for guest_requests module."""

from django.urls import path
from . import views

urlpatterns = [
    path("", views.requests_page_view, name="requests_page"),
    path("staff/update-status/", views.api_staff_update_request_status, name="staff_update_request_status"),
]
