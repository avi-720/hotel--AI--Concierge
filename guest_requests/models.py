"""Guest service request model for housekeeping, amenities, dining, and maintenance."""

from django.conf import settings
from django.db import models

from bookings.models import Booking


class GuestRequest(models.Model):
    """Represents a real-time service request submitted by an authenticated guest."""

    TYPE_TOWELS = "extra_towels"
    TYPE_WATER = "drinking_water"
    TYPE_CLEANING = "room_cleaning"
    TYPE_FOOD = "food_service"
    TYPE_MAINTENANCE = "maintenance"
    TYPE_LAUNDRY = "laundry"
    TYPE_OTHER = "other"

    REQUEST_TYPE_CHOICES = [
        (TYPE_TOWELS, "Extra Towels"),
        (TYPE_WATER, "Drinking Water"),
        (TYPE_CLEANING, "Room Cleaning"),
        (TYPE_FOOD, "Food Service"),
        (TYPE_MAINTENANCE, "Maintenance"),
        (TYPE_LAUNDRY, "Laundry"),
        (TYPE_OTHER, "Other Guest Request"),
    ]

    PRIORITY_LOW = "low"
    PRIORITY_NORMAL = "normal"
    PRIORITY_HIGH = "high"
    PRIORITY_URGENT = "urgent"

    PRIORITY_CHOICES = [
        (PRIORITY_LOW, "Low"),
        (PRIORITY_NORMAL, "Normal"),
        (PRIORITY_HIGH, "High"),
        (PRIORITY_URGENT, "Urgent"),
    ]

    STATUS_PENDING = "pending"
    STATUS_ACCEPTED = "accepted"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_ACCEPTED, "Accepted"),
        (STATUS_IN_PROGRESS, "In Progress"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    request_id = models.CharField(max_length=24, unique=True, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="guest_requests",
    )
    booking = models.ForeignKey(
        Booking,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="service_requests",
    )
    room_number = models.CharField(max_length=16, db_index=True)
    request_type = models.CharField(max_length=32, choices=REQUEST_TYPE_CHOICES, default=TYPE_OTHER)
    description = models.TextField()
    priority = models.CharField(max_length=16, choices=PRIORITY_CHOICES, default=PRIORITY_NORMAL)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
    )
    staff_notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "status"]),
            models.Index(fields=["request_id"]),
        ]

    def __str__(self) -> str:
        return f"{self.request_id} (Room {self.room_number}) - {self.get_status_display()}"
