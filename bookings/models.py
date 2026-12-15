"""Booking model with validation, indexing, and unique reservation references."""

from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from rooms.models import Room


class Booking(models.Model):
    """Represents a confirmed or cancelled guest room reservation."""

    STATUS_CONFIRMED = "confirmed"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHECKED_IN = "checked_in"
    STATUS_COMPLETED = "completed"

    STATUS_CHOICES = [
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_CHECKED_IN, "Checked In"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    booking_reference = models.CharField(max_length=24, unique=True, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name="bookings",
    )
    check_in = models.DateField(db_index=True)
    check_out = models.DateField(db_index=True)
    guest_count = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    special_requests = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CONFIRMED,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["room", "check_in", "check_out", "status"]),
            models.Index(fields=["user", "status"]),
        ]

    def clean(self) -> None:
        if self.check_in and self.check_out and self.check_out <= self.check_in:
            raise ValidationError("Check-out date must be after check-in date.")
        if self.room_id and self.guest_count > self.room.category.max_capacity:
            raise ValidationError(
                f"{self.room.category.name} accommodates up to {self.room.category.max_capacity} guests."
            )

    @property
    def nights(self) -> int:
        if self.check_in and self.check_out:
            return max(1, (self.check_out - self.check_in).days)
        return 1

    def __str__(self) -> str:
        return f"{self.booking_reference} - {self.user.username} ({self.room.room_number})"
