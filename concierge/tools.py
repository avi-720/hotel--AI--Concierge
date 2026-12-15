"""
Google ADK function tools for AI Hotel Concierge.
All tools execute real queries and transactional writes against the MySQL database via Django ORM.
Authenticated user context is bound per-request via ContextVar so the LLM cannot spoof user identity.
"""

from asgiref.sync import sync_to_async
from contextvars import ContextVar
from typing import Optional

from django.db.models import Q

from bookings.models import Booking
from bookings.services import (
    cancel_user_booking,
    create_booking,
    find_available_rooms,
    parse_date_string,
    serialize_booking,
)
from guest_requests.models import GuestRequest
from guest_requests.services import create_service_request, serialize_guest_request
from hotel_info.models import HotelInformation, LocalRecommendation

# Context variable holding the authenticated Django User (or None for anonymous visitors).
current_user_var: ContextVar[Optional[object]] = ContextVar("current_user_var", default=None)


def _get_authenticated_user():
    user = current_user_var.get()
    if user is not None and getattr(user, "is_authenticated", False):
        return user
    return None


# ---------------------------------------------------------------------------
# Room availability
# ---------------------------------------------------------------------------

def _check_room_availability_sync(
    check_in: str,
    check_out: str,
    guests: int = 1,
    room_type: str = "",
) -> dict:
    """Query MySQL for room availability using Django's synchronous ORM."""
    try:
        parsed_in = parse_date_string(check_in)
        parsed_out = parse_date_string(check_out)

        rooms = find_available_rooms(
            check_in=parsed_in,
            check_out=parsed_out,
            guests=int(guests),
            room_type=room_type.strip() or None,
        )

        if not rooms:
            return {
                "success": True,
                "available_count": 0,
                "message": "No rooms match those dates, guest count, and room type.",
                "rooms": [],
            }

        return {
            "success": True,
            "available_count": len(rooms),
            "check_in": parsed_in.isoformat(),
            "check_out": parsed_out.isoformat(),
            "guests": int(guests),
            "rooms": [
                {
                    "room_number": r["room_number"],
                    "category": r["category"],
                    "view_type": r["view_type"],
                    "max_capacity": r["max_capacity"],
                    "price_per_night": r["price_per_night"],
                    "nights": r["nights"],
                    "total_price": r["total_price"],
                }
                for r in rooms
            ],
        }
    except Exception as exc:
        return {"success": False, "error": str(exc)}


async def check_room_availability(
    check_in: str,
    check_out: str,
    guests: int = 1,
    room_type: str = "",
) -> dict:
    """Check available hotel rooms safely from the async ADK agent."""
    return await sync_to_async(
        _check_room_availability_sync,
        thread_sensitive=True,
    )(
        check_in=check_in,
        check_out=check_out,
        guests=guests,
        room_type=room_type,
    )


# ---------------------------------------------------------------------------
# Room booking
# ---------------------------------------------------------------------------

def _book_room_sync(
    check_in: str,
    check_out: str,
    guests: int,
    room_type: str,
    user_confirmed: bool = False,
    special_requests: str = "",
) -> dict:
    """
    Create a reservation in MySQL after authentication and explicit confirmation.

    user_confirmed must be True only after the guest explicitly confirms booking.
    """
    user = _get_authenticated_user()
    if user is None:
        return {
            "success": False,
            "auth_required": True,
            "error": "Guest authentication is required before creating a booking. Please ask the guest to sign in at /accounts/login/.",
        }

    if not user_confirmed:
        return {
            "success": False,
            "confirmation_required": True,
            "error": "Booking was not committed because explicit guest confirmation (user_confirmed=True) has not been received yet.",
        }

    try:
        parsed_in = parse_date_string(check_in)
        parsed_out = parse_date_string(check_out)
        booking = create_booking(
            user=user,
            check_in=parsed_in,
            check_out=parsed_out,
            guests=int(guests),
            room_type=room_type.strip() or None,
            special_requests=special_requests,
        )
        return {
            "success": True,
            "message": "Reservation confirmed and saved.",
            "booking": serialize_booking(booking),
        }
    except Exception as exc:
        return {"success": False, "error": str(exc)}


async def book_room(
    check_in: str,
    check_out: str,
    guests: int,
    room_type: str,
    user_confirmed: bool = False,
    special_requests: str = "",
) -> dict:
    """Create a booking safely from the async ADK agent."""
    return await sync_to_async(
        _book_room_sync,
        thread_sensitive=True,
    )(
        check_in=check_in,
        check_out=check_out,
        guests=guests,
        room_type=room_type,
        user_confirmed=user_confirmed,
        special_requests=special_requests,
    )


# ---------------------------------------------------------------------------
# Booking details
# ---------------------------------------------------------------------------

def _get_booking_details_sync(booking_reference: str = "") -> dict:
    user = _get_authenticated_user()
    if user is None:
        return {
            "success": False,
            "auth_required": True,
            "error": "Please sign in to view your reservation details.",
        }

    ref = booking_reference.strip()
    if ref:
        booking = (
            Booking.objects.select_related("room", "room__category")
            .filter(user=user, booking_reference__iexact=ref)
            .first()
        )
        if booking is None:
            return {
                "success": False,
                "error": f"No booking with reference '{ref}' was found under your account.",
            }
        return {"success": True, "booking": serialize_booking(booking)}

    bookings = (
        Booking.objects.select_related("room", "room__category")
        .filter(user=user)
        .order_by("-created_at")[:5]
    )
    return {
        "success": True,
        "count": len(bookings),
        "bookings": [serialize_booking(b) for b in bookings],
    }


async def get_booking_details(booking_reference: str = "") -> dict:
    return await sync_to_async(
        _get_booking_details_sync,
        thread_sensitive=True,
    )(booking_reference=booking_reference)


# ---------------------------------------------------------------------------
# Booking cancellation
# ---------------------------------------------------------------------------

def _cancel_booking_sync(booking_reference: str, user_confirmed: bool = False) -> dict:
    user = _get_authenticated_user()
    if user is None:
        return {
            "success": False,
            "auth_required": True,
            "error": "Please sign in before cancelling a reservation.",
        }

    if not user_confirmed:
        return {
            "success": False,
            "confirmation_required": True,
            "error": "Please confirm with the guest that they definitely wish to cancel this booking before setting user_confirmed=True.",
        }

    try:
        booking = cancel_user_booking(user=user, booking_reference=booking_reference)
        return {
            "success": True,
            "message": f"Booking {booking.booking_reference} has been cancelled.",
            "booking": serialize_booking(booking),
        }
    except Exception as exc:
        return {"success": False, "error": str(exc)}


async def cancel_booking(booking_reference: str, user_confirmed: bool = False) -> dict:
    return await sync_to_async(
        _cancel_booking_sync,
        thread_sensitive=True,
    )(
        booking_reference=booking_reference,
        user_confirmed=user_confirmed,
    )


# ---------------------------------------------------------------------------
# Guest service requests
# ---------------------------------------------------------------------------

def _create_guest_request_sync(
    request_type: str,
    request_description: str,
    room_number_or_booking_ref: str = "",
    priority: str = "normal",
) -> dict:
    user = _get_authenticated_user()
    if user is None:
        return {
            "success": False,
            "auth_required": True,
            "error": "Please sign in to submit a room service or housekeeping request.",
        }

    try:
        guest_req = create_service_request(
            user=user,
            request_type=request_type,
            description=request_description,
            room_or_booking_ref=room_number_or_booking_ref,
            priority=priority,
        )
        return {
            "success": True,
            "message": "Guest service request logged with reception.",
            "request": serialize_guest_request(guest_req),
        }
    except Exception as exc:
        return {"success": False, "error": str(exc)}


async def create_guest_request(
    request_type: str,
    request_description: str,
    room_number_or_booking_ref: str = "",
    priority: str = "normal",
) -> dict:
    return await sync_to_async(
        _create_guest_request_sync,
        thread_sensitive=True,
    )(
        request_type=request_type,
        request_description=request_description,
        room_number_or_booking_ref=room_number_or_booking_ref,
        priority=priority,
    )


def _get_guest_request_status_sync(request_id: str = "") -> dict:
    user = _get_authenticated_user()
    if user is None:
        return {
            "success": False,
            "auth_required": True,
            "error": "Please sign in to check your service request status.",
        }

    cleaned_id = request_id.strip()
    if cleaned_id:
        guest_req = (
            GuestRequest.objects.select_related("booking")
            .filter(user=user, request_id__iexact=cleaned_id)
            .first()
        )
        if guest_req is None:
            return {
                "success": False,
                "error": f"No service request found with ID '{cleaned_id}'.",
            }
        return {"success": True, "request": serialize_guest_request(guest_req)}

    recent = (
        GuestRequest.objects.select_related("booking")
        .filter(user=user)
        .order_by("-created_at")[:5]
    )
    return {
        "success": True,
        "count": len(recent),
        "requests": [serialize_guest_request(item) for item in recent],
    }


async def get_guest_request_status(request_id: str = "") -> dict:
    return await sync_to_async(
        _get_guest_request_status_sync,
        thread_sensitive=True,
    )(request_id=request_id)


# ---------------------------------------------------------------------------
# Hotel information
# ---------------------------------------------------------------------------

def _get_hotel_information_sync(information_category: str = "") -> dict:
    keyword = information_category.strip()
    qs = HotelInformation.objects.filter(is_active=True)

    if keyword:
        filtered = qs.filter(
            Q(category__icontains=keyword)
            | Q(title__icontains=keyword)
            | Q(summary__icontains=keyword)
        )
        if filtered.exists():
            qs = filtered

    items = [
        {
            "category": item.category,
            "title": item.title,
            "summary": item.summary,
            "hours_or_details": item.hours_or_details,
            "location_in_hotel": item.location_in_hotel,
        }
        for item in qs
    ]
    return {"success": True, "count": len(items), "information": items}


async def get_hotel_information(information_category: str = "") -> dict:
    return await sync_to_async(
        _get_hotel_information_sync,
        thread_sensitive=True,
    )(information_category=information_category)


# ---------------------------------------------------------------------------
# Local recommendations
# ---------------------------------------------------------------------------

def _get_local_recommendations_sync(
    location: str = "Nashik",
    category: str = "",
    preferences: str = "",
) -> dict:
    qs = LocalRecommendation.objects.filter(is_active=True)

    if location.strip():
        loc_qs = qs.filter(city__icontains=location.strip())
        if loc_qs.exists():
            qs = loc_qs

    if category.strip():
        cat_qs = qs.filter(category__icontains=category.strip())
        if cat_qs.exists():
            qs = cat_qs

    if preferences.strip():
        pref_qs = qs.filter(
            Q(description__icontains=preferences.strip())
            | Q(highlights__icontains=preferences.strip())
        )
        if pref_qs.exists():
            qs = pref_qs

    recs = [
        {
            "name": rec.name,
            "city": rec.city,
            "category": rec.get_category_display(),
            "description": rec.description,
            "distance_from_hotel": rec.distance_from_hotel,
            "highlights": rec.highlights,
            "is_sample_content": rec.is_sample_content,
        }
        for rec in qs
    ]
    return {
        "success": True,
        "content_notice": "Sample hotel guide data stored in the hotel database. Confirm live opening hours with reception.",
        "count": len(recs),
        "recommendations": recs,
    }


async def get_local_recommendations(
    location: str = "Nashik",
    category: str = "",
    preferences: str = "",
) -> dict:
    return await sync_to_async(
        _get_local_recommendations_sync,
        thread_sensitive=True,
    )(
        location=location,
        category=category,
        preferences=preferences,
    )


ALL_CONCIERGE_TOOLS = [
    check_room_availability,
    book_room,
    get_booking_details,
    cancel_booking,
    create_guest_request,
    get_guest_request_status,
    get_hotel_information,
    get_local_recommendations,
]
