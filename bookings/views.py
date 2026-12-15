"""Django template views and JSON API endpoints for bookings."""

import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from rooms.models import RoomCategory
from .models import Booking
from .services import (
    cancel_user_booking,
    create_booking,
    parse_date_string,
    serialize_booking,
)


@login_required
def bookings_page_view(request):
    """Render the guest booking creation and reservation history page."""
    bookings = (
        Booking.objects.filter(user=request.user)
        .select_related("room", "room__category")
        .order_by("-created_at")
    )
    categories = RoomCategory.objects.all()
    today = timezone.localdate()
    return render(
        request,
        "bookings.html",
        {
            "bookings": bookings,
            "categories": categories,
            "default_check_in": (today + timezone.timedelta(days=1)).isoformat(),
            "default_check_out": (today + timezone.timedelta(days=3)).isoformat(),
            "min_date": today.isoformat(),
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def api_bookings_collection(request):
    """GET: List authenticated user's bookings. POST: Create a validated reservation in MySQL."""
    if request.method == "GET":
        bookings = (
            Booking.objects.filter(user=request.user)
            .select_related("room", "room__category")
            .order_by("-created_at")
        )
        return JsonResponse(
            {
                "success": True,
                "bookings": [serialize_booking(b) for b in bookings],
            }
        )

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"success": False, "error": "Invalid JSON request body."}, status=400)

    check_in_str = payload.get("check_in", "")
    check_out_str = payload.get("check_out", "")
    room_type = payload.get("room_type") or None
    room_id_raw = payload.get("room_id")
    special_requests = str(payload.get("special_requests", ""))[:500]

    try:
        guests = int(payload.get("guests", 1))
        room_id = int(room_id_raw) if room_id_raw is not None and str(room_id_raw).strip() else None
        check_in = parse_date_string(check_in_str)
        check_out = parse_date_string(check_out_str)
        booking = create_booking(
            user=request.user,
            check_in=check_in,
            check_out=check_out,
            guests=guests,
            room_type=room_type,
            room_id=room_id,
            special_requests=special_requests,
        )
    except ValueError as exc:
        return JsonResponse({"success": False, "error": str(exc)}, status=400)

    return JsonResponse(
        {
            "success": True,
            "message": f"Reservation confirmed! Reference: {booking.booking_reference}",
            "booking": serialize_booking(booking),
        },
        status=201,
    )


@login_required
@require_POST
def api_cancel_booking(request):
    """Cancel an authenticated guest's booking by booking_reference."""
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"success": False, "error": "Invalid JSON request body."}, status=400)

    booking_reference = str(payload.get("booking_reference", "")).strip()
    if not booking_reference:
        return JsonResponse({"success": False, "error": "booking_reference is required."}, status=400)

    try:
        booking = cancel_user_booking(request.user, booking_reference)
    except ValueError as exc:
        return JsonResponse({"success": False, "error": str(exc)}, status=400)

    return JsonResponse(
        {
            "success": True,
            "message": f"Reservation {booking.booking_reference} has been cancelled.",
            "booking": serialize_booking(booking),
        }
    )
