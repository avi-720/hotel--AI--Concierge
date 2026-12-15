"""Room categories and physical room inventory models."""

from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models


class RoomCategory(models.Model):
    """Defines a hotel suite category such as Standard, Deluxe, or Premium."""

    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True)
    description = models.TextField()
    base_price_per_night = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("1.00"))],
    )
    max_capacity = models.PositiveSmallIntegerField(default=2, validators=[MinValueValidator(1)])
    size_sqft = models.PositiveIntegerField(default=320)
    amenities = models.TextField(help_text="Comma-separated list of included amenities.")
    image_path = models.CharField(
        max_length=255,
        default="/static/images/room-standard.jpg",
        help_text="Static path or URL for category showcase image.",
    )
    is_featured = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["base_price_per_night"]
        verbose_name = "Room Category"
        verbose_name_plural = "Room Categories"

    def __str__(self) -> str:
        return f"{self.name} (INR {self.base_price_per_night}/night)"

    def amenity_list(self) -> list[str]:
        return [item.strip() for item in self.amenities.split(",") if item.strip()]


class Room(models.Model):
    """Represents an individual bookable room in the hotel."""

    STATUS_AVAILABLE = "available"
    STATUS_MAINTENANCE = "maintenance"
    STATUS_OCCUPIED = "occupied"

    STATUS_CHOICES = [
        (STATUS_AVAILABLE, "Available"),
        (STATUS_MAINTENANCE, "Maintenance"),
        (STATUS_OCCUPIED, "Occupied"),
    ]

    room_number = models.CharField(max_length=16, unique=True, db_index=True)
    category = models.ForeignKey(RoomCategory, on_delete=models.PROTECT, related_name="rooms")
    floor = models.PositiveSmallIntegerField(default=1)
    view_type = models.CharField(max_length=80, default="Courtyard View")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["room_number"]
        verbose_name = "Room"
        verbose_name_plural = "Rooms"

    def __str__(self) -> str:
        return f"Room {self.room_number} - {self.category.name}"
