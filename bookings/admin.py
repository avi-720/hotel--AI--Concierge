"""Django admin configuration for Booking management."""

from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "booking_reference",
        "user",
        "room",
        "check_in",
        "check_out",
        "guest_count",
        "total_price",
        "status",
        "created_at",
    )
    list_filter = ("status", "room__category", "check_in")
    list_editable = ("status",)
    search_fields = ("booking_reference", "user__username", "user__email", "room__room_number")
    readonly_fields = ("booking_reference", "total_price", "created_at", "updated_at")
