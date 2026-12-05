import io
import json
import os
from datetime import timedelta
from unittest.mock import patch
from urllib.error import URLError

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Category, Meal


class DashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = User.objects.create_user(username="student")
        cls.other_student = User.objects.create_user(username="other-student")
        cls.category = Category.objects.create(name="Lunch")
        cls.today = timezone.localdate()

    def add_meal(self, user, name, calories, date=None):
        return Meal.objects.create(
            user=user, name=name, calories=calories,
            date=date or self.today, category=self.category,
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(response, "/login/?next=/dashboard/")

    def test_today_totals_and_recent_meals_are_scoped_to_signed_in_user(self):
        self.add_meal(self.student, "Example lunch", 1100)
        self.add_meal(self.student, "Yesterday's meal", 500, self.today - timedelta(days=1))
        self.add_meal(self.other_student, "Another student's meal", 800)
        self.client.force_login(self.student)

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.context["summary"]["total_calories"], 1100)
        self.assertEqual(response.context["summary"]["remaining"], 900)
        self.assertEqual(response.context["summary"]["progress"], 55)
        self.assertEqual(response.context["summary"]["meal_count"], 1)
        self.assertContains(response, "Yesterday&#x27;s meal")
        self.assertNotContains(response, "Another student")

    def test_empty_day_and_progress_cap(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["summary"]["total_calories"], 0)
        self.assertContains(response, "No meals recorded yet.")

        self.add_meal(self.student, "Example above the goal", 2500)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["summary"]["total_calories"], 2500)
        self.assertEqual(response.context["summary"]["remaining"], 0)
        self.assertEqual(response.context["summary"]["progress"], 100)

    def test_summary_api_returns_only_signed_in_users_totals(self):
        url = reverse("summary_api")
        self.assertEqual(self.client.get(url).status_code, 401)
        self.client.force_login(self.student)
        self.add_meal(self.student, "Example meal", 450)
        self.add_meal(self.other_student, "Private meal", 650)

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total_calories"], 450)
        self.assertNotContains(response, "Private meal")
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertEqual(self.client.post(url).status_code, 405)

    @patch.dict(os.environ, {"GEMINI_API_KEY": ""})
    @patch("pages.advisor.urlopen")
    def test_offline_advice_needs_neither_key_nor_network(self, open_url):
        self.client.force_login(self.student)
        url = reverse("dashboard")
        self.assertNotContains(self.client.get(url), "Ask Gemini")
        response = self.client.post(url, {"mode": "demo"})
        self.assertContains(response, "Offline demo")
        open_url.assert_not_called()

    @patch.dict(os.environ, {"GEMINI_API_KEY": "example-test-key", "GEMINI_MODEL": "test-model"})
    @patch("pages.advisor.urlopen")
    def test_gemini_receives_only_aggregate_numbers_and_escapes_its_reply(self, open_url):
        self.client.force_login(self.student)
        self.add_meal(self.student, "Private meal name", 450)
        open_url.return_value = io.BytesIO(json.dumps({
            "candidates": [{"content": {"parts": [{"text": "<example advice>"}]}}],
        }).encode())

        response = self.client.post(reverse("dashboard"), {"mode": "gemini"})

        self.assertContains(response, "&lt;example advice&gt;")
        self.assertNotContains(response, "example-test-key")
        request = open_url.call_args.args[0]
        prompt = json.loads(request.data)["contents"][0]["parts"][0]["text"]
        self.assertIn('{"meal_count": 1, "total_calories": 450, "example_goal": 2000}', prompt)
        self.assertNotIn("Private meal name", prompt)
        self.assertNotIn(self.student.username, prompt)
        self.assertTrue(request.full_url.endswith("/test-model:generateContent"))
        self.assertEqual(request.get_header("X-goog-api-key"), "example-test-key")

    @patch.dict(os.environ, {"GEMINI_API_KEY": "example-test-key"})
    @patch("pages.advisor.urlopen", side_effect=URLError("unreachable"))
    def test_gemini_failure_leaves_the_dashboard_and_demo_available(self, open_url):
        self.client.force_login(self.student)
        url = reverse("dashboard")
        self.assertEqual(self.client.get(url).status_code, 200)
        open_url.assert_not_called()

        response = self.client.post(url, {"mode": "gemini"})
        self.assertContains(response, "Gemini is unavailable")
        self.assertContains(response, "Try Offline Demo")

    def test_advisor_post_is_csrf_protected(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.student)
        response = client.post(reverse("dashboard"), {"mode": "demo"})
        self.assertEqual(response.status_code, 403)
