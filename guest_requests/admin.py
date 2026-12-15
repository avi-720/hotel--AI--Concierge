"""Django admin configuration for GuestRequest management by hotel staff."""

from django.contrib import admin
from .models import GuestRequest


@admin.register(GuestRequest)
class GuestRequestAdmin(admin.ModelAdmin):
    list_display = (
        "request_id",
        "room_number",
        "user",
        "request_type",
        "priority",
        "status",
        "created_at",
        "updated_at",
    )
    list_filter = ("status", "priority", "request_type", "created_at")
    list_editable = ("status", "priority")
    search_fields = ("request_id", "room_number", "user__username", "description")
    readonly_fields = ("request_id", "created_at", "updated_at")
