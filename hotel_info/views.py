"""Home page view and JSON endpoints for hotel information and local recommendations."""

from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_GET

from rooms.models import RoomCategory
from .models import HotelInformation, LocalRecommendation


def home_view(request):
    """Render the main luxury hotel landing page."""
    featured_categories = RoomCategory.objects.filter(is_featured=True)[:3]
    hotel_info_items = HotelInformation.objects.filter(is_active=True)[:6]
    recommendations = LocalRecommendation.objects.filter(is_active=True)[:4]
    today = timezone.localdate()

    return render(
        request,
        "home.html",
        {
            "featured_categories": featured_categories,
            "hotel_info_items": hotel_info_items,
            "recommendations": recommendations,
            "default_check_in": (today + timezone.timedelta(days=1)).isoformat(),
            "default_check_out": (today + timezone.timedelta(days=3)).isoformat(),
            "min_date": today.isoformat(),
        },
    )


@require_GET
def api_hotel_information(request):
    """Return hotel information filtered by optional category query param."""
    category = request.GET.get("category", "").strip()
    qs = HotelInformation.objects.filter(is_active=True)
    if category:
        qs = qs.filter(Q(category__icontains=category) | Q(title__icontains=category) | Q(summary__icontains=category))

    items = [
        {
            "category": item.category,
            "title": item.title,
            "summary": item.summary,
            "hours_or_details": item.hours_or_details,
            "location_in_hotel": item.location_in_hotel,
        }
        for item in qs
    ]
    return JsonResponse({"success": True, "count": len(items), "information": items})


@require_GET
def api_local_recommendations(request):
    """Return database-backed local recommendations around Nashik, Maharashtra."""
    location = request.GET.get("location", "").strip()
    category = request.GET.get("category", "").strip()
    preferences = request.GET.get("preferences", "").strip()

    qs = LocalRecommendation.objects.filter(is_active=True)
    if location:
        qs = qs.filter(city__icontains=location)
    if category:
        qs = qs.filter(category__icontains=category)
    if preferences:
        qs = qs.filter(Q(description__icontains=preferences) | Q(highlights__icontains=preferences))

    items = [
        {
            "name": rec.name,
            "city": rec.city,
            "category": rec.category,
            "category_label": rec.get_category_display(),
            "description": rec.description,
            "distance_from_hotel": rec.distance_from_hotel,
            "highlights": rec.highlights,
            "is_sample_content": rec.is_sample_content,
        }
        for rec in qs
    ]
    return JsonResponse(
        {
            "success": True,
            "note": "Sample hotel guide content managed in the hotel database. Live timings should be confirmed with reception.",
            "count": len(items),
            "recommendations": items,
        }
    )
