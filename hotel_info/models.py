"""Models for hotel policies/information and editable local recommendations."""

from django.db import models


class HotelInformation(models.Model):
    """Stores structured hotel policy and amenity knowledge queried by guests and AI tools."""

    category = models.CharField(max_length=64, unique=True, db_index=True)
    title = models.CharField(max_length=120)
    summary = models.TextField()
    hours_or_details = models.CharField(max_length=160, blank=True, default="")
    location_in_hotel = models.CharField(max_length=120, blank=True, default="")
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]
        verbose_name = "Hotel Information"
        verbose_name_plural = "Hotel Information"

    def __str__(self) -> str:
        return self.title


class LocalRecommendation(models.Model):
    """Editable database-backed local attractions, dining, and sightseeing guide."""

    CATEGORY_SIGHTSEEING = "sightseeing"
    CATEGORY_DINING = "dining"
    CATEGORY_VINEYARD = "vineyard"
    CATEGORY_SHOPPING = "shopping"
    CATEGORY_HERITAGE = "heritage"

    CATEGORY_CHOICES = [
        (CATEGORY_SIGHTSEEING, "Sightseeing"),
        (CATEGORY_DINING, "Restaurants & Dining"),
        (CATEGORY_VINEYARD, "Vineyards"),
        (CATEGORY_SHOPPING, "Shopping"),
        (CATEGORY_HERITAGE, "Heritage & Temples"),
    ]

    name = models.CharField(max_length=120)
    city = models.CharField(max_length=80, default="Nashik, Maharashtra", db_index=True)
    category = models.CharField(max_length=32, choices=CATEGORY_CHOICES, default=CATEGORY_SIGHTSEEING, db_index=True)
    description = models.TextField()
    distance_from_hotel = models.CharField(max_length=64, blank=True, default="")
    highlights = models.CharField(max_length=255, blank=True, default="")
    is_sample_content = models.BooleanField(
        default=True,
        help_text="Indicates curated sample hotel content editable in Django Admin.",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Local Recommendation"
        verbose_name_plural = "Local Recommendations"

    def __str__(self) -> str:
        return f"{self.name} ({self.city})"
