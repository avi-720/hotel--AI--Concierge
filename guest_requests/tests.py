"""Tests for guest service request creation, status lookup, and validation."""

import json
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class GuestRequestTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="guest_req", password="GuestPass#2026")
        self.other_user = User.objects.create_user(username="guest_other", password="GuestPass#2026")

    def test_create_and_retrieve_guest_request(self):
        self.client.force_login(self.user)
        create_res = self.client.post(
            reverse("api_guest_requests_collection"),
            data=json.dumps(
                {
                    "room_number": "101",
                    "request_type": "extra_towels",
                    "description": "Please send two extra bath towels.",
                    "priority": "normal",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(create_res.status_code, 201)
        req_id = create_res.json()["request"]["request_id"]

        status_res = self.client.get(reverse("api_guest_request_status"), {"request_id": req_id})
        self.assertEqual(status_res.status_code, 200)
        self.assertEqual(status_res.json()["request"]["status"], "pending")

        # Another guest should not see this request
        self.client.force_login(self.other_user)
        other_res = self.client.get(reverse("api_guest_request_status"), {"request_id": req_id})
        self.assertEqual(other_res.status_code, 404)

    def test_empty_description_validation(self):
        self.client.force_login(self.user)
        bad_res = self.client.post(
            reverse("api_guest_requests_collection"),
            data=json.dumps({"room_number": "101", "request_type": "water", "description": ""}),
            content_type="application/json",
        )
        self.assertEqual(bad_res.status_code, 400)
