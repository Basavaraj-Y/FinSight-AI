from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from transactions.models import Category


class AnalyticsTests(APITestCase):
    def setUp(self):
        users = get_user_model().objects
        self.user = users.create_user(username="a", email="a@example.test")
        self.other = users.create_user(username="b", email="b@example.test")
        self.client.force_authenticate(self.user)
        self.food = Category.objects.get(slug="food")

    def add(self, day, amount, slug="food", owner=None):
        category = Category.objects.get(slug=slug)
        return (owner or self.user).transactions.create(
            transaction_date=day, category=category, transaction_type=category.kind,
            amount=amount, description=slug)

    def get(self, route, **params):
        return self.client.get(f"/api/analytics/{route}/", {"month": "2024-02"} | params)

    def test_totals_and_history(self):
        self.add("2023-12-31", "100", "salary")
        self.add("2024-01-31", "20")
        self.add("2024-02-01", "1000.50", "salary")
        self.add("2024-02-29", "200.10")
        self.add("2024-02-12", "50.02", "shopping")
        self.add("2024-03-01", "100")
        self.add("2024-02-13", "9999", owner=self.other)
        report = self.get("summary").json()
        self.assertEqual(report["current"]["balance"], 750.38)
        self.assertEqual(report["ledger_balance"], 830.38)
        self.assertEqual(report["current"]["rate"], 75)
        self.assertEqual(len(report["recent"]), 3)
        self.assertEqual(report["previous"]["expense"], 20)
        data = self.get("monthly", months=4).json()
        self.assertEqual([m["month"] for m in data], ["2023-11", "2023-12", "2024-01", "2024-02"])
        self.assertEqual([m["expense"] for m in data], [0, 0, 20, 250.12])
        insights = self.get("insights").json()
        self.assertEqual(insights["expense_change"], 230.12)
        self.assertEqual(insights["top_category"]["name"], "Food")

    def test_budget_status_and_shares(self):
        self.add("2024-02-01", "60.01")
        self.add("2024-02-02", "40", "rent")
        self.user.budgets.create(year=2024, month=2, amount="100")
        self.user.budgets.create(year=2024, month=2, category=self.food, amount="60.01")
        self.other.budgets.create(year=2024, month=2, amount="900")
        result = self.get("categories").json()
        overall, food = result["budgets"]
        self.assertTrue(overall["exceeded"])
        self.assertEqual(overall["remaining"], -0.01)
        self.assertEqual(overall["utilization"], 100.01)
        self.assertFalse(food["exceeded"])
        self.assertEqual(food["spent"], 60.01)
        self.assertEqual(result["categories"][0]["share"], 60)

    def test_saved_predictions(self):
        entry = self.add("2024-02-10", "500")
        def check(status):
            self.user.predictions.create(prediction_type="anomaly", transaction=entry,
                                         model_name="fixture", output_payload={"status": status})
        check("unusual")
        check("unusual")
        self.assertEqual(len(self.get("insights").json()["alerts"]), 1)
        check("normal")
        self.assertEqual(self.get("insights").json()["alerts"], [])
        check("unusual")
        entry.amount = 75
        entry.save()
        self.assertEqual(self.get("insights").json()["checked"], 0)
        for user, amount in [(self.user, 40), (self.user, 60), (self.other, 900)]:
            user.predictions.create(prediction_type="forecast", model_name="fixture",
                                    output_payload={"month": "2024-02", "predicted_expenses": amount})
        self.assertEqual(self.get("monthly").json()[-1]["predicted"], 60)

    def test_empty_invalid_and_private(self):
        self.assertIsNone(self.get("summary").json()["current"]["rate"])
        self.assertIsNone(self.get("insights").json()["expense_change"])
        self.assertEqual(self.get("monthly", months=37).status_code, 400)
        self.assertEqual(self.get("categories", month="2024-13").status_code, 400)
        self.client.force_authenticate(None)
        for route in ("summary", "monthly", "categories", "insights"):
            self.assertEqual(self.get(route).status_code, 401)
