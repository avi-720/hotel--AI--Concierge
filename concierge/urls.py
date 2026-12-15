"""URL routing for concierge chat page."""

from django.urls import path
from . import views

urlpatterns = [
    path("", views.concierge_page_view, name="concierge_page"),
]
