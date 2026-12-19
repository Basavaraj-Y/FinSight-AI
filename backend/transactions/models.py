"""
Transaction and category models.

Amounts use DecimalField (not float) so rupees and paise stay exact.
Categories are shared lookup rows; transactions always belong to one user.
"""
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    class Kind(models.TextChoices):
        INCOME = "income", "Income"
        EXPENSE = "expense", "Expense"

    name = models.CharField(max_length=50)
    slug = models.SlugField(max_length=60)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    is_system = models.BooleanField(
        default=True,
        help_text="System categories are seeded and used by the ML classifier.",
    )

    class Meta:
        db_table = "categories"
        ordering = ["kind", "name"]
        constraints = [
            models.UniqueConstraint(fields=["slug", "kind"], name="unique_category_slug_kind"),
        ]

    def __str__(self):
        return f"{self.name} ({self.kind})"


class Transaction(models.Model):
    class Type(models.TextChoices):
        INCOME = "income", "Income"
        EXPENSE = "expense", "Expense"

    class PaymentMethod(models.TextChoices):
        UPI = "upi", "UPI"
        CARD = "card", "Card"
        CASH = "cash", "Cash"
        NET_BANKING = "net_banking", "Net Banking"
        WALLET = "wallet", "Wallet"
        OTHER = "other", "Other"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="transactions",
    )
    description = models.CharField(max_length=255)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    transaction_type = models.CharField(max_length=10, choices=Type.choices)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="transactions",
    )
    transaction_date = models.DateField()
    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.UPI,
    )
    notes = models.TextField(blank=True)
    is_ai_classified = models.BooleanField(default=False)
    ai_confidence = models.FloatField(null=True, blank=True)
    user_corrected_category = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "transactions"
        ordering = ["-transaction_date", "-created_at"]
        indexes = [
            models.Index(fields=["user", "transaction_date"]),
            models.Index(fields=["user", "transaction_type"]),
            models.Index(fields=["user", "category"]),
        ]

    def clean(self):
        if self.category_id and self.category.kind != self.transaction_type:
            raise ValidationError(
                {"category": "Category kind must match the transaction type (income/expense)."}
            )
        if self.ai_confidence is not None and not (0.0 <= self.ai_confidence <= 1.0):
            raise ValidationError({"ai_confidence": "Confidence must be between 0 and 1."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.transaction_type} ₹{self.amount} — {self.description}"
