"""Django views and JSON API endpoints for guest service requests."""

import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_http_methods

from bookings.models import Booking
from .models import GuestRequest
from .services import VALID_STATUSES, create_service_request, serialize_guest_request


@login_required
def requests_page_view(request):
    """Render the guest service request portal."""
    guest_requests = (
        GuestRequest.objects.filter(user=request.user)
        .select_related("booking", "booking__room")
        .order_by("-created_at")
    )
    active_bookings = (
        Booking.objects.filter(
            user=request.user,
            status__in=[Booking.STATUS_CONFIRMED, Booking.STATUS_CHECKED_IN],
        )
        .select_related("room")
        .order_by("-created_at")
    )
    return render(
        request,
        "requests.html",
        {
            "guest_requests": guest_requests,
            "active_bookings": active_bookings,
            "request_types": GuestRequest.REQUEST_TYPE_CHOICES,
            "priorities": GuestRequest.PRIORITY_CHOICES,
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def api_guest_requests_collection(request):
    """GET: List user's requests. POST: Create a new guest service request in MySQL."""
    if request.method == "GET":
        qs = GuestRequest.objects.filter(user=request.user).select_related("booking").order_by("-created_at")
        return JsonResponse(
            {
                "success": True,
                "requests": [serialize_guest_request(item) for item in qs],
            }
        )

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"success": False, "error": "Invalid JSON request body."}, status=400)

    try:
        guest_req = create_service_request(
            user=request.user,
            request_type=str(payload.get("request_type", "other")),
            description=str(payload.get("description", "")),
            room_or_booking_ref=str(payload.get("room_number") or payload.get("booking_reference") or ""),
            priority=str(payload.get("priority", "normal")),
        )
    except ValueError as exc:
        return JsonResponse({"success": False, "error": str(exc)}, status=400)

    return JsonResponse(
        {
            "success": True,
            "message": f"Service request {guest_req.request_id} created.",
            "request": serialize_guest_request(guest_req),
        },
        status=201,
    )


@login_required
@require_GET
def api_guest_request_status(request):
    """Retrieve status for a specific request_id owned by the authenticated user (or staff)."""
    request_id = request.GET.get("request_id", "").strip()
    if not request_id:
        return JsonResponse({"success": False, "error": "request_id query parameter is required."}, status=400)

    qs = GuestRequest.objects.select_related("booking").filter(request_id__iexact=request_id)
    if not request.user.is_staff:
        qs = qs.filter(user=request.user)

    guest_req = qs.first()
    if guest_req is None:
        return JsonResponse(
            {"success": False, "error": f"No service request found with ID '{request_id}'."},
            status=404,
        )

    return JsonResponse({"success": True, "request": serialize_guest_request(guest_req)})


@login_required
@require_http_methods(["POST"])
def api_staff_update_request_status(request):
    """Staff-only endpoint for updating a guest request status."""
    if not request.user.is_staff:
        return JsonResponse({"success": False, "error": "Staff permissions required."}, status=403)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"success": False, "error": "Invalid JSON body."}, status=400)

    request_id = str(payload.get("request_id", "")).strip()
    new_status = str(payload.get("status", "")).strip().lower()
    staff_notes = str(payload.get("staff_notes", "")).strip()

    if new_status not in VALID_STATUSES:
        return JsonResponse({"success": False, "error": "Invalid status value."}, status=400)

    guest_req = GuestRequest.objects.filter(request_id__iexact=request_id).first()
    if not guest_req:
        return JsonResponse({"success": False, "error": "Request not found."}, status=404)

    guest_req.status = new_status
    if staff_notes:
        guest_req.staff_notes = staff_notes[:500]
    guest_req.save(update_fields=["status", "staff_notes", "updated_at"])
    return JsonResponse({"success": True, "request": serialize_guest_request(guest_req)})
