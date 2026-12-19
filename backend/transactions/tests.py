from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Category, Transaction

User = get_user_model()


class TransactionModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="payee",
            email="payee@finsight.test",
            password="StrongPass123",
        )
        self.food = Category.objects.get(slug="food", kind=Category.Kind.EXPENSE)
        self.salary = Category.objects.get(slug="salary", kind=Category.Kind.INCOME)

    def test_default_expense_categories_seeded(self):
        names = set(
            Category.objects.filter(kind=Category.Kind.EXPENSE).values_list("name", flat=True)
        )
        self.assertTrue(
            {"Food", "Rent", "Shopping", "Transport", "Utilities",
             "Entertainment", "Healthcare", "Education", "Other"}.issubset(names)
        )

    def test_expense_cannot_use_income_category(self):
        tx = Transaction(
            user=self.user,
            description="Mismatch",
            amount=Decimal("100.00"),
            transaction_type=Transaction.Type.EXPENSE,
            category=self.salary,
            transaction_date=date.today(),
        )
        with self.assertRaises(ValidationError):
            tx.save()

    def test_valid_expense_persists(self):
        tx = Transaction.objects.create(
            user=self.user,
            description="Lunch at canteen",
            amount=Decimal("180.50"),
            transaction_type=Transaction.Type.EXPENSE,
            category=self.food,
            transaction_date=date.today(),
            payment_method=Transaction.PaymentMethod.UPI,
        )
        self.assertEqual(tx.amount, Decimal("180.50"))
        self.assertEqual(self.user.transactions.count(), 1)
