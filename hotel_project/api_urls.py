"""Centralized JSON API endpoints for bookings, guest requests, concierge chat, and hotel data."""

from django.urls import path

from bookings.views import api_bookings_collection, api_cancel_booking
from concierge.views import api_concierge_chat, api_concierge_history
from guest_requests.views import api_guest_request_status, api_guest_requests_collection
from hotel_info.views import api_hotel_information, api_local_recommendations
from rooms.views import api_room_availability

urlpatterns = [
    path("rooms/availability/", api_room_availability, name="api_room_availability"),
    path("bookings/", api_bookings_collection, name="api_bookings_collection"),
    path("bookings/cancel/", api_cancel_booking, name="api_cancel_booking"),
    path("guest-requests/", api_guest_requests_collection, name="api_guest_requests_collection"),
    path("guest-requests/status/", api_guest_request_status, name="api_guest_request_status"),
    path("concierge/chat/", api_concierge_chat, name="api_concierge_chat"),
    path("concierge/history/", api_concierge_history, name="api_concierge_history"),
    path("hotel-information/", api_hotel_information, name="api_hotel_information"),
    path("recommendations/", api_local_recommendations, name="api_local_recommendations"),
]
