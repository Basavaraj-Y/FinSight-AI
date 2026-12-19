from datetime import date
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from transactions.models import Category, Transaction
from . import services


class PredictionTests(APITestCase):
    def setUp(self):
        users = get_user_model().objects
        self.user = users.create_user(username="first", email="first@example.test")
        self.other = users.create_user(username="second", email="second@example.test")
        self.client.force_authenticate(self.user)
        self.food = Category.objects.get(slug="food")
        self.expense = dict(description="pizza delivery", transaction_date="2025-03-01",
                            amount="350", transaction_type="expense")

    def test_protected_endpoints(self):
        self.client.force_authenticate(None)
        for name in ("classify", "detect-anomalies"):
            self.assertEqual(self.client.post(f"/api/ai/{name}/").status_code, 401)
        for name in ("forecast", "model-metrics"):
            self.assertEqual(self.client.get(f"/api/ai/{name}/").status_code, 401)

    def test_classification_and_correction(self):
        url = "/api/ai/classify/"
        self.assertEqual(self.client.post(url, {"description": "123"}).status_code, 400)
        preview = self.client.post(url, {"description": self.expense["description"]})
        self.assertEqual(preview.status_code, 200)
        self.assertTrue(0 <= preview.data["confidence"] <= 1)
        result = self.client.post("/api/transactions/", self.expense, format="json")
        self.assertEqual(result.status_code, 201, result.data)
        self.assertTrue(result.data["is_ai_classified"])
        self.assertEqual(result.data["category"], preview.data["category_id"])
        entry = self.user.transactions.get()
        original = entry.predictions.get().output_payload
        replacement = Category.objects.filter(kind="expense").exclude(pk=entry.category_id).first()
        changed = self.client.patch(f"/api/transactions/{entry.pk}/",
                                    {"category": replacement.pk, "ai_confidence": 1}, format="json")
        self.assertTrue(changed.data["user_corrected_category"])
        self.assertFalse(changed.data["is_ai_classified"])
        self.assertIsNone(changed.data["ai_confidence"])
        self.assertEqual(entry.predictions.get().output_payload, original)
        self.assertEqual(self.user.predictions.count(), 2)
        self.assertFalse(self.other.predictions.exists())

    def test_manual_category_bypasses_classifier(self):
        with patch.object(services, "classify", side_effect=AssertionError):
            response = self.client.post("/api/transactions/", self.expense | {"category": self.food.pk})
        self.assertEqual(response.status_code, 201)
        self.assertFalse(response.data["is_ai_classified"])
        self.assertFalse(self.user.predictions.exists())

    def test_no_automatic_income(self):
        response = self.client.post("/api/transactions/", self.expense | {"transaction_type": "income"})
        self.assertEqual(response.status_code, 400)

    def test_anomaly_scope_fallback_and_personal(self):
        url = "/api/ai/detect-anomalies/"
        target = self.user.transactions.create(**(self.expense | {"amount": "95000"}), category=self.food)
        data = {"transaction_id": target.pk}
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.post(url, data).status_code, 404)
        self.client.force_authenticate(self.user)
        fallback = self.client.post(url, data)
        self.assertEqual(fallback.data["source"], "public_inr")
        self.assertTrue(fallback.data["warning"])
        self.assertEqual(fallback.data["status"], "unusual")
        self.assertGreater(fallback.data["score"], 0)
        self.seed(31, date(2025, 2, 1))
        personal = self.client.post(url, data)
        self.assertEqual(personal.data["source"], "personal")
        self.assertEqual(personal.data["history_count"], 31)
        self.assertEqual(personal.data["reference_median"], 115)
        self.assertEqual(target.predictions.count(), 2)

    def seed(self, count, day=None):
        Transaction.objects.bulk_create([
            Transaction(user=self.user, category=self.food, transaction_type="expense",
                        transaction_date=day or date(2024 + i // 12, i % 12 + 1, 1),
                        description="food", amount=100 + i)
            for i in range(count)
        ])

    @patch("ai_engine.services.timezone.localdate", return_value=date(2026, 1, 15))
    def test_forecast(self, today):
        url = "/api/ai/forecast/"
        self.seed(25)
        response = self.client.get(url)
        self.assertEqual(response.data["history_months"], 24)
        self.assertEqual(response.data["month"], "2026-02")
        self.assertGreater(response.data["predicted_expenses"], 0)
        self.assertEqual(self.user.predictions.get().prediction_type, "forecast")
        self.user.transactions.filter(transaction_date=date(2025, 11, 1)).delete()
        self.assertEqual(self.client.get(url).data["history_months"], 1)
        self.client.force_authenticate(self.other)
        thin = self.client.get(url)
        self.assertIsNone(thin.data["predicted_expenses"])
        self.assertTrue(thin.data["warning"])

    def test_metrics_and_missing_artifact(self):
        result = self.client.get("/api/ai/model-metrics/")
        self.assertEqual(set(result.data), {"classification", "forecast", "anomaly"})
        services.artifact.cache_clear()
        with patch.object(services, "ROOT", Path("/nonexistent")):
            response = self.client.post("/api/transactions/", self.expense)
            self.assertEqual(response.status_code, 503)
            self.assertFalse(self.user.transactions.exists())
