"""Tests for AI Concierge chat endpoint and validation with mocked Gemini/ADK calls."""

import json
from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse


class ConciergeChatTests(TestCase):
    @patch("concierge.views.send_message_to_concierge")
    def test_concierge_chat_endpoint_returns_reply_and_persists_history(self, mock_agent):
        mock_agent.return_value = "Breakfast is served daily from 7:00 AM to 10:30 AM at The Conservatory."

        res = self.client.post(
            reverse("api_concierge_chat"),
            data=json.dumps({"message": "What time is breakfast?"}),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data["success"])
        self.assertIn("7:00 AM", data["reply"])
        self.assertEqual(len(data["history"]), 2)
        mock_agent.assert_called_once()

    def test_empty_message_rejected(self):
        res = self.client.post(
            reverse("api_concierge_chat"),
            data=json.dumps({"message": "   "}),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 400)
