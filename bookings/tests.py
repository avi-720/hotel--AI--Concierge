"""Tests for room availability, booking creation, conflict prevention, and cancellation."""

import json
from datetime import timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from bookings.models import Booking
from rooms.models import Room, RoomCategory


class BookingSystemTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="guest1", password="GuestPass#2026", email="g1@example.com")
        self.other_user = User.objects.create_user(username="guest2", password="GuestPass#2026", email="g2@example.com")
        self.category = RoomCategory.objects.create(
            name="Deluxe Room",
            slug="deluxe",
            description="Spacious hillside room.",
            base_price_per_night=Decimal("7000.00"),
            max_capacity=3,
            size_sqft=420,
            amenities="King Bed, Wi-Fi, Breakfast",
        )
        self.room = Room.objects.create(room_number="201", category=self.category, floor=2, view_type="Hill View")
        self.check_in = (timezone.localdate() + timedelta(days=5)).isoformat()
        self.check_out = (timezone.localdate() + timedelta(days=8)).isoformat()

    def test_room_availability_and_booking_creation(self):
        avail_res = self.client.get(
            reverse("api_room_availability"),
            {"check_in": self.check_in, "check_out": self.check_out, "guests": 2},
        )
        self.assertEqual(avail_res.status_code, 200)
        self.assertEqual(avail_res.json()["available_count"], 1)

        # Unauthenticated booking attempt should redirect to login
        unauth_res = self.client.post(
            reverse("api_bookings_collection"),
            data=json.dumps({"check_in": self.check_in, "check_out": self.check_out, "guests": 2, "room_type": "Deluxe"}),
            content_type="application/json",
        )
        self.assertEqual(unauth_res.status_code, 302)

        self.client.force_login(self.user)
        create_res = self.client.post(
            reverse("api_bookings_collection"),
            data=json.dumps({"check_in": self.check_in, "check_out": self.check_out, "guests": 2, "room_type": "Deluxe"}),
            content_type="application/json",
        )
        self.assertEqual(create_res.status_code, 201)
        payload = create_res.json()
        self.assertTrue(payload["success"])
        self.assertEqual(payload["booking"]["total_price"], 21000.0)

        # Overlapping booking for the same room must fail
        self.client.force_login(self.other_user)
        conflict_res = self.client.post(
            reverse("api_bookings_collection"),
            data=json.dumps({"check_in": self.check_in, "check_out": self.check_out, "guests": 2, "room_id": self.room.id}),
            content_type="application/json",
        )
        self.assertEqual(conflict_res.status_code, 400)

    def test_booking_cancellation_ownership(self):
        self.client.force_login(self.user)
        create_res = self.client.post(
            reverse("api_bookings_collection"),
            data=json.dumps({"check_in": self.check_in, "check_out": self.check_out, "guests": 2, "room_type": "Deluxe"}),
            content_type="application/json",
        )
        ref = create_res.json()["booking"]["booking_reference"]

        # Another guest cannot cancel guest1's booking
        self.client.force_login(self.other_user)
        forbidden_cancel = self.client.post(
            reverse("api_cancel_booking"),
            data=json.dumps({"booking_reference": ref}),
            content_type="application/json",
        )
        self.assertEqual(forbidden_cancel.status_code, 400)

        # Original owner can cancel
        self.client.force_login(self.user)
        ok_cancel = self.client.post(
            reverse("api_cancel_booking"),
            data=json.dumps({"booking_reference": ref}),
            content_type="application/json",
        )
        self.assertEqual(ok_cancel.status_code, 200)
        self.assertEqual(Booking.objects.get(booking_reference=ref).status, Booking.STATUS_CANCELLED)
