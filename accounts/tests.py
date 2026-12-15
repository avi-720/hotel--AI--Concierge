"""Tests for guest registration, login, and protected dashboard access."""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import GuestProfile


class AuthenticationTests(TestCase):
    def test_guest_registration_creates_user_and_profile(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "ananya_k",
                "first_name": "Ananya",
                "last_name": "Kulkarni",
                "email": "ananya@example.com",
                "phone_number": "+91 9876543210",
                "password1": "StrongHotelPass#2026",
                "password2": "StrongHotelPass#2026",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="ananya_k")
        self.assertTrue(GuestProfile.objects.filter(user=user).exists())

    def test_login_and_protected_dashboard_access(self):
        dashboard_url = reverse("dashboard")
        anon_res = self.client.get(dashboard_url)
        self.assertEqual(anon_res.status_code, 302)

        User.objects.create_user(username="rohan", password="SafePassword#123", email="rohan@example.com")
        logged_in = self.client.login(username="rohan", password="SafePassword#123")
        self.assertTrue(logged_in)

        auth_res = self.client.get(dashboard_url)
        self.assertEqual(auth_res.status_code, 200)
