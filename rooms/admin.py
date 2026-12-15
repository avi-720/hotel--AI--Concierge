"""Django admin configuration for RoomCategory and Room."""

from django.contrib import admin
from .models import Room, RoomCategory


@admin.register(RoomCategory)
class RoomCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "base_price_per_night", "max_capacity", "size_sqft", "is_featured")
    list_editable = ("base_price_per_night", "is_featured")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "amenities")


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ("room_number", "category", "floor", "view_type", "status", "is_active")
    list_filter = ("category", "status", "floor", "is_active")
    list_editable = ("status", "is_active")
    search_fields = ("room_number", "view_type")
