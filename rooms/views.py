"""Views and JSON availability API for rooms."""

from datetime import date
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_GET

from bookings.services import find_available_rooms, parse_date_string
from .models import RoomCategory


def rooms_list_view(request):
    """Render the room catalog page with optional live date-range availability filtering."""
    categories = RoomCategory.objects.prefetch_related("rooms").all()
    check_in_str = request.GET.get("check_in", "")
    check_out_str = request.GET.get("check_out", "")
    guests_str = request.GET.get("guests", "2")
    selected_category = request.GET.get("category", "")

    availability_results = None
    error_message = None

    if check_in_str and check_out_str:
        try:
            check_in = parse_date_string(check_in_str)
            check_out = parse_date_string(check_out_str)
            guests = int(guests_str or "2")
            availability_results = find_available_rooms(
                check_in=check_in,
                check_out=check_out,
                guests=guests,
                room_type=selected_category or None,
            )
        except ValueError as exc:
            error_message = str(exc)

    return render(
        request,
        "rooms.html",
        {
            "categories": categories,
            "availability_results": availability_results,
            "error_message": error_message,
            "check_in": check_in_str or timezone.localdate().isoformat(),
            "check_out": check_out_str or (timezone.localdate() + timezone.timedelta(days=2)).isoformat(),
            "guests": guests_str,
            "selected_category": selected_category,
            "today": date.today().isoformat(),
        },
    )


@require_GET
def api_room_availability(request):
    """JSON endpoint returning real-time available rooms from MySQL."""
    check_in_str = request.GET.get("check_in", "")
    check_out_str = request.GET.get("check_out", "")
    guests_raw = request.GET.get("guests", "1")
    room_type = request.GET.get("room_type", "").strip() or None

    if not check_in_str or not check_out_str:
        return JsonResponse(
            {"success": False, "error": "Both check_in and check_out query parameters (YYYY-MM-DD) are required."},
            status=400,
        )

    try:
        guests = int(guests_raw)
        if guests < 1:
            raise ValueError("Guest count must be at least 1.")
        check_in = parse_date_string(check_in_str)
        check_out = parse_date_string(check_out_str)
        available = find_available_rooms(
            check_in=check_in,
            check_out=check_out,
            guests=guests,
            room_type=room_type,
        )
    except ValueError as exc:
        return JsonResponse({"success": False, "error": str(exc)}, status=400)

    return JsonResponse(
        {
            "success": True,
            "check_in": check_in_str,
            "check_out": check_out_str,
            "guests": guests,
            "available_count": len(available),
            "rooms": available,
        }
    )
