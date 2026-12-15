"""Domain services for guest service request creation and status lookups."""

import secrets
from typing import Optional

from django.db import transaction
from django.utils import timezone

from bookings.models import Booking
from .models import GuestRequest

VALID_TYPES = {choice[0] for choice in GuestRequest.REQUEST_TYPE_CHOICES}
VALID_PRIORITIES = {choice[0] for choice in GuestRequest.PRIORITY_CHOICES}
VALID_STATUSES = {choice[0] for choice in GuestRequest.STATUS_CHOICES}


def generate_request_id() -> str:
    """Generate a unique guest service request ID like REQ-2026-3049."""
    year = timezone.localdate().year
    for _ in range(25):
        suffix = 1000 + secrets.randbelow(9000)
        req_id = f"REQ-{year}-{suffix}"
        if not GuestRequest.objects.filter(request_id=req_id).exists():
            return req_id
    return f"REQ-{year}-{secrets.token_hex(3).upper()}"


def normalize_request_type(raw_type: str) -> str:
    cleaned = (raw_type or "other").strip().lower().replace(" ", "_")
    if cleaned in VALID_TYPES:
        return cleaned
    mapping = {
        "towels": GuestRequest.TYPE_TOWELS,
        "towel": GuestRequest.TYPE_TOWELS,
        "water": GuestRequest.TYPE_WATER,
        "cleaning": GuestRequest.TYPE_CLEANING,
        "housekeeping": GuestRequest.TYPE_CLEANING,
        "food": GuestRequest.TYPE_FOOD,
        "dining": GuestRequest.TYPE_FOOD,
        "room_service": GuestRequest.TYPE_FOOD,
        "repair": GuestRequest.TYPE_MAINTENANCE,
    }
    return mapping.get(cleaned, GuestRequest.TYPE_OTHER)


@transaction.atomic
def create_service_request(
    user,
    request_type: str,
    description: str,
    room_or_booking_ref: str = "",
    priority: str = "normal",
) -> GuestRequest:
    """Persist a new guest service request in MySQL linked to an optional booking."""
    desc = (description or "").strip()
    if not desc:
        raise ValueError("Please provide a description of what you need.")

    cleaned_priority = (priority or "normal").strip().lower()
    if cleaned_priority not in VALID_PRIORITIES:
        cleaned_priority = GuestRequest.PRIORITY_NORMAL

    ref_input = (room_or_booking_ref or "").strip()
    linked_booking: Optional[Booking] = None
    room_number = ""

    if ref_input:
        linked_booking = (
            Booking.objects.select_related("room")
            .filter(user=user, booking_reference__iexact=ref_input)
            .first()
        )
        if linked_booking:
            room_number = linked_booking.room.room_number
        else:
            room_number = ref_input[:16]
    else:
        latest_booking = (
            Booking.objects.select_related("room")
            .filter(user=user, status__in=[Booking.STATUS_CONFIRMED, Booking.STATUS_CHECKED_IN])
            .order_by("-created_at")
            .first()
        )
        if latest_booking:
            linked_booking = latest_booking
            room_number = latest_booking.room.room_number

    if not room_number:
        raise ValueError("Please specify your room number or booking reference.")

    guest_req = GuestRequest.objects.create(
        request_id=generate_request_id(),
        user=user,
        booking=linked_booking,
        room_number=room_number,
        request_type=normalize_request_type(request_type),
        description=desc[:800],
        priority=cleaned_priority,
        status=GuestRequest.STATUS_PENDING,
    )
    return guest_req


def serialize_guest_request(req: GuestRequest) -> dict:
    return {
        "request_id": req.request_id,
        "room_number": req.room_number,
        "booking_reference": req.booking.booking_reference if req.booking else None,
        "request_type": req.request_type,
        "request_type_label": req.get_request_type_display(),
        "description": req.description,
        "priority": req.priority,
        "priority_label": req.get_priority_display(),
        "status": req.status,
        "status_label": req.get_status_display(),
        "staff_notes": req.staff_notes,
        "created_at": req.created_at.isoformat(),
        "updated_at": req.updated_at.isoformat(),
    }
