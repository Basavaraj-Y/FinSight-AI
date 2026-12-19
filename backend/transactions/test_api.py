from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Category, Transaction

ROOT = "/api/transactions/"
HEADER = "description,amount,transaction_type,category,transaction_date,payment_method\n"
LUNCH = '"Lunch, coffee",150.50,expense,Food,2026-01-01,UPI\n'


class TransactionAPITests(APITestCase):
    def setUp(self):
        users = get_user_model().objects
        self.owner = users.create_user(username="a", email="a@example.test")
        self.other = users.create_user(username="b", email="b@example.test")
        access = RefreshToken.for_user(self.owner).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        self.food = Category.objects.get(slug="food").pk
        self.salary = Category.objects.get(slug="salary").pk
        self.expense = {
            "description": "Lunch", "amount": "15.01", "category": self.food,
            "transaction_type": "expense", "transaction_date": "2026-01-01",
        }
        self.income = self.expense | {
            "description": "Pay", "category": self.salary, "transaction_type": "income",
            "transaction_date": "2026-02-01", "notes": "January work",
        }

    def create(self, payload):
        result = self.client.post(ROOT, payload, format="json")
        self.assertEqual(result.status_code, 201, result.data)
        return ROOT + str(result.data["id"]) + "/"

    def upload(self, content):
        file = SimpleUploadedFile("data.csv", content, content_type="text/csv")
        return self.client.post(ROOT + "import/", {"file": file}, format="multipart")

    def test_crud(self):
        categories = self.client.get(ROOT + "categories/").data
        self.assertIn(self.food, [item["id"] for item in categories])
        url = self.create(self.expense | {"user": self.other.pk, "is_ai_classified": True})
        detail = self.client.get(url).data
        self.assertEqual(detail["user"], self.owner.pk)
        self.assertEqual(detail["amount"], "15.01")
        self.assertFalse(Transaction.objects.get().is_ai_classified)
        self.assertEqual(self.client.put(url, self.income, format="json").status_code, 200)
        changed = self.client.patch(url, {"amount": "180", "user": self.other.pk}, format="json")
        self.assertEqual(changed.data["amount"], "180.00")
        self.assertEqual(changed.data["category_name"], "Salary")
        self.assertEqual(changed.data["user"], self.owner.pk)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Transaction.objects.exists())

    def test_private_records(self):
        url = self.create(self.expense)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(ROOT).data["count"], 0)
        for method in ("get", "put", "patch", "delete"):
            self.assertEqual(getattr(self.client, method)(url).status_code, 404)
        self.assertEqual(self.owner.transactions.count(), 1)

    def test_login_required(self):
        self.client.credentials()
        for path in (ROOT, ROOT + "categories/"):
            self.assertEqual(self.client.get(path).status_code, 401)
        self.assertEqual(self.client.post(ROOT, self.expense).status_code, 401)
        self.assertEqual(self.upload((HEADER + LUNCH).encode()).status_code, 401)

    def test_invalid_fields_and_partial_updates(self):
        url = self.create(self.expense)
        for change in ({"amount": "0"}, {"amount": "-1"}, {"amount": "1.001"},
                       {"category": self.salary}, {"transaction_type": "income"},
                       {"transaction_date": "2026-02-30"}, {"payment_method": "unknown"}):
            result = self.client.patch(url, change, format="json")
            self.assertEqual(result.status_code, 400, change)
        self.assertEqual(self.client.get(url).data["amount"], "15.01")

    def test_history(self):
        self.create(self.expense)
        self.create(self.income)
        results = self.client.get(ROOT).data["results"]
        self.assertEqual([row["description"] for row in results], ["Pay", "Lunch"])
        for query in ({"search": "LUN"}, {"transaction_type": "expense"},
                      {"category": self.food}, {"date_to": "2026-01-01"}):
            self.assertEqual(self.client.get(ROOT, query).data["results"], results[1:])
        query = {"search": "work", "date_from": "2026-02-01", "category": self.salary}
        self.assertEqual(self.client.get(ROOT, query).data["results"], results[:1])
        query["date_to"] = "2025-01-01"
        self.assertEqual(self.client.get(ROOT, query).status_code, 400)

    def test_import_reports_bad_rows(self):
        csv = (HEADER + LUNCH + "Bad,0,expense,Salary,2026-01-02,cash\n"
               "Short,1\nPay,20000,income,salary,2026-02-01,\n")
        response = self.upload(csv.encode("utf-8-sig"))
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["imported"], 2)
        self.assertEqual(response.data["rejected"], 2)
        self.assertEqual([e["row"] for e in response.data["errors"]], [3, 4])
        self.assertIn("amount", response.data["errors"][0]["errors"])
        self.assertIn("category", response.data["errors"][0]["errors"])
        self.assertEqual(self.owner.transactions.count(), 2)
        self.assertEqual(self.owner.transactions.get(category_id=self.food).description, "Lunch, coffee")

    def test_bad_files_never_write(self):
        for content in (b"", b"\xff", b"user,amount\n1,100", HEADER.encode(),
                        (HEADER + LUNCH + '"unclosed').encode(),
                        (HEADER + LUNCH * 501).encode(),
                        (HEADER + LUNCH.replace("Food", "Unknown")).encode()):
            self.assertEqual(self.upload(content).status_code, 400)
            self.assertFalse(Transaction.objects.exists())
