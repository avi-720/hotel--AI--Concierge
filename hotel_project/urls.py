"""Root URL routing for AI Hotel Concierge."""

from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path

from hotel_info.views import home_view


def health_check_view(request):
    """Lightweight health check endpoint for Docker and AWS load balancers."""
    return JsonResponse({"status": "healthy", "service": "ai-hotel-concierge"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check_view, name="health_check"),
    path("", home_view, name="home"),
    path("accounts/", include("accounts.urls")),
    path("rooms/", include("rooms.urls")),
    path("bookings/", include("bookings.urls")),
    path("requests/", include("guest_requests.urls")),
    path("concierge/", include("concierge.urls")),
    path("api/", include("hotel_project.api_urls")),
]
