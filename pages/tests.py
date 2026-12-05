from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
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
