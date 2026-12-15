"""Django admin configuration for HotelInformation and LocalRecommendation."""

from django.contrib import admin
from .models import HotelInformation, LocalRecommendation


@admin.register(HotelInformation)
class HotelInformationAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "hours_or_details", "location_in_hotel", "is_active", "updated_at")
    list_filter = ("is_active",)
    list_editable = ("is_active",)
    search_fields = ("title", "category", "summary")


@admin.register(LocalRecommendation)
class LocalRecommendationAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "category", "distance_from_hotel", "is_sample_content", "is_active")
    list_filter = ("category", "city", "is_sample_content", "is_active")
    list_editable = ("is_active",)
    search_fields = ("name", "description", "highlights", "city")
