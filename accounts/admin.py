"""Django admin registration for GuestProfile."""

from django.contrib import admin
from .models import GuestProfile


@admin.register(GuestProfile)
class GuestProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone_number", "city", "country", "loyalty_tier", "updated_at")
    list_filter = ("loyalty_tier", "country")
    search_fields = ("user__username", "user__email", "user__first_name", "user__last_name", "phone_number")
    readonly_fields = ("created_at", "updated_at")
