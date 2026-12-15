"""Guest profile model extending Django's built-in User model."""

from django.contrib.auth.models import User
from django.db import models


class GuestProfile(models.Model):
    """Stores hospitality-specific preferences and contact details for a registered guest."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="guest_profile")
    phone_number = models.CharField(max_length=20, blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    country = models.CharField(max_length=100, blank=True, default="India")
    preferences = models.TextField(
        blank=True,
        default="",
        help_text="Dietary notes, pillow preferences, or accessibility requests.",
    )
    loyalty_tier = models.CharField(
        max_length=20,
        choices=[("Silver", "Silver"), ("Gold", "Gold"), ("Platinum", "Platinum")],
        default="Silver",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Guest Profile"
        verbose_name_plural = "Guest Profiles"

    def __str__(self) -> str:
        return f"{self.user.get_full_name() or self.user.username} ({self.loyalty_tier})"
