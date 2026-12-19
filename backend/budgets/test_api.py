from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from transactions.models import Category


class BudgetTests(APITestCase):
    def test_monthly_limits_and_ownership(self):
        users = get_user_model().objects
        owner = users.create_user(username="a", email="a@example.test")
        other = users.create_user(username="b", email="b@example.test")
        url = "/api/budgets/"
        body = {"month": 4, "year": 2026, "amount": "2000", "category": None}
        self.assertEqual(self.client.get(url).status_code, 401)
        self.client.force_authenticate(owner)
        result = self.client.post(url, body, format="json")
        self.assertEqual(result.status_code, 201, result.data)
        self.assertEqual(result.data["category_name"], "Overall")
        detail = url + str(result.data["id"]) + "/"
        self.assertEqual(self.client.post(url, body, format="json").status_code, 400)
        for change in ({"amount": "0"}, {"month": 13},
                       {"category": Category.objects.get(slug="salary").pk}):
            self.assertEqual(self.client.patch(detail, change, format="json").status_code, 400)
        food = Category.objects.get(slug="food")
        category = self.client.post(url, body | {"category": food.pk}, format="json")
        self.assertEqual(category.status_code, 201)
        self.assertEqual(category.data["category_name"], "Food")
        self.client.force_authenticate(other)
        self.assertEqual(self.client.get(url).data["count"], 0)
        self.assertEqual(self.client.delete(detail).status_code, 404)
        self.assertEqual(self.client.put(detail, body, format="json").status_code, 404)
        self.client.force_authenticate(owner)
        self.assertEqual(self.client.delete(detail).status_code, 204)
