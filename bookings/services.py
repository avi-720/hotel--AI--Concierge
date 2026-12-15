"""Transactional booking domain services shared by Django views and Google ADK tools."""

import secrets
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from rooms.models import Room
from .models import Booking


def parse_date_string(value: str) -> date:
    """Parse YYYY-MM-DD date strings and raise a clear ValueError on invalid format."""
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except (ValueError, AttributeError) as exc:
        raise ValueError(f"Invalid date '{value}'. Expected YYYY-MM-DD format.") from exc


def validate_stay_dates(check_in: date, check_out: date) -> int:
    """Validate check-in and check-out dates and return total night count."""
    today = timezone.localdate()
    if check_in < today:
        raise ValueError("Check-in date cannot be in the past.")
    if check_out <= check_in:
        raise ValueError("Check-out date must be after the check-in date.")
    nights = (check_out - check_in).days
    if nights > 30:
        raise ValueError("Online reservations are limited to 30 consecutive nights. Please contact reception for extended stays.")
    return nights


def generate_booking_reference() -> str:
    """Generate a unique booking reference like HC-2026-4821."""
    year = timezone.localdate().year
    for _ in range(25):
        suffix = 1000 + secrets.randbelow(9000)
        ref = f"HC-{year}-{suffix}"
        if not Booking.objects.filter(booking_reference=ref).exists():
            return ref
    return f"HC-{year}-{secrets.token_hex(3).upper()}"


def _conflicting_room_ids(check_in: date, check_out: date):
    """Return IDs of rooms that already have active bookings overlapping [check_in, check_out)."""
    return Booking.objects.filter(
        status__in=[Booking.STATUS_CONFIRMED, Booking.STATUS_CHECKED_IN],
        check_in__lt=check_out,
        check_out__gt=check_in,
    ).values_list("room_id", flat=True)


def find_available_rooms(
    check_in: date,
    check_out: date,
    guests: int,
    room_type: Optional[str] = None,
) -> list[dict]:
    """Query MySQL for rooms matching guest capacity, optional category, and open dates."""
    nights = validate_stay_dates(check_in, check_out)
    if guests < 1:
        raise ValueError("Guest count must be at least 1.")

    conflict_ids = _conflicting_room_ids(check_in, check_out)

    queryset = (
        Room.objects.select_related("category")
        .filter(
            is_active=True,
            status=Room.STATUS_AVAILABLE,
            category__max_capacity__gte=guests,
        )
        .exclude(id__in=conflict_ids)
    )

    if room_type:
        cleaned = room_type.strip()
        queryset = queryset.filter(
            Q(category__name__icontains=cleaned) | Q(category__slug__iexact=cleaned.lower())
        )

    results = []
    for room in queryset.order_by("category__base_price_per_night", "room_number"):
        total = room.category.base_price_per_night * Decimal(nights)
        results.append(
            {
                "room_id": room.id,
                "room_number": room.room_number,
                "category": room.category.name,
                "category_slug": room.category.slug,
                "floor": room.floor,
                "view_type": room.view_type,
                "max_capacity": room.category.max_capacity,
                "size_sqft": room.category.size_sqft,
                "price_per_night": float(room.category.base_price_per_night),
                "nights": nights,
                "total_price": float(total),
                "amenities": room.category.amenity_list(),
                "description": room.category.description,
                "image_path": room.category.image_path,
            }
        )
    return results


@transaction.atomic
def create_booking(
    user,
    check_in: date,
    check_out: date,
    guests: int,
    room_type: Optional[str] = None,
    room_id: Optional[int] = None,
    special_requests: str = "",
) -> Booking:
    """Atomically lock a matching available room and persist a confirmed Booking in MySQL."""
    nights = validate_stay_dates(check_in, check_out)
    if guests < 1:
        raise ValueError("Number of guests must be at least 1.")

    candidate_qs = (
        Room.objects.select_for_update()
        .select_related("category")
        .filter(
            is_active=True,
            status=Room.STATUS_AVAILABLE,
            category__max_capacity__gte=guests,
        )
    )

    if room_id is not None:
        candidate_qs = candidate_qs.filter(id=room_id)
    elif room_type:
        cleaned = room_type.strip()
        candidate_qs = candidate_qs.filter(
            Q(category__name__icontains=cleaned) | Q(category__slug__iexact=cleaned.lower())
        )

    chosen_room = None
    for room in candidate_qs.order_by("category__base_price_per_night", "room_number"):
        has_conflict = Booking.objects.filter(
            room=room,
            status__in=[Booking.STATUS_CONFIRMED, Booking.STATUS_CHECKED_IN],
            check_in__lt=check_out,
            check_out__gt=check_in,
        ).exists()
        if not has_conflict:
            chosen_room = room
            break

    if chosen_room is None:
        raise ValueError("No matching rooms are available for the selected dates and guest count.")

    total_price = chosen_room.category.base_price_per_night * Decimal(nights)
    booking = Booking.objects.create(
        booking_reference=generate_booking_reference(),
        user=user,
        room=chosen_room,
        check_in=check_in,
        check_out=check_out,
        guest_count=guests,
        total_price=total_price,
        special_requests=special_requests.strip(),
        status=Booking.STATUS_CONFIRMED,
    )
    return booking


@transaction.atomic
def cancel_user_booking(user, booking_reference: str) -> Booking:
    """Cancel an authenticated user's reservation after verifying ownership."""
    ref = booking_reference.strip().upper()
    booking = (
        Booking.objects.select_for_update()
        .select_related("room", "room__category")
        .filter(booking_reference__iexact=ref, user=user)
        .first()
    )
    if booking is None:
        raise ValueError(f"No reservation found with reference '{ref}' for your account.")

    if booking.status == Booking.STATUS_CANCELLED:
        raise ValueError(f"Reservation {booking.booking_reference} is already cancelled.")

    if booking.status == Booking.STATUS_COMPLETED:
        raise ValueError(f"Reservation {booking.booking_reference} has already been completed and cannot be cancelled.")

    booking.status = Booking.STATUS_CANCELLED
    booking.save(update_fields=["status", "updated_at"])
    return booking


def serialize_booking(booking: Booking) -> dict:
    """Convert a Booking model instance into a safe JSON-serializable dictionary."""
    return {
        "booking_reference": booking.booking_reference,
        "room_number": booking.room.room_number,
        "room_category": booking.room.category.name,
        "view_type": booking.room.view_type,
        "check_in": booking.check_in.isoformat(),
        "check_out": booking.check_out.isoformat(),
        "nights": booking.nights,
        "guest_count": booking.guest_count,
        "total_price": float(booking.total_price),
        "special_requests": booking.special_requests,
        "status": booking.status,
        "created_at": booking.created_at.isoformat(),
    }
