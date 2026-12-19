"""
Monthly budgets: one overall budget per user/month, plus optional category caps.

Budget tracking itself is arithmetic (actual vs planned). Machine learning is
not used here — that keeps results explainable for a college project demo.
"""
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Budget(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="budgets",
    )
    year = models.PositiveIntegerField(validators=[MinValueValidator(2000)])
    month = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
    )
    category = models.ForeignKey(
        "transactions.Category",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="budgets",
        help_text="Leave empty for the overall monthly budget.",
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "budgets"
        ordering = ["-year", "-month"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "year", "month", "category"],
                condition=models.Q(category__isnull=False),
                name="unique_category_budget",
            ),
            models.UniqueConstraint(
                fields=["user", "year", "month"],
                condition=models.Q(category__isnull=True),
                name="unique_overall_budget",
            ),
        ]

    def clean(self):
        if self.category_id and self.category.kind != "expense":
            raise ValidationError({"category": "Budgets apply to expense categories only."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        label = self.category.name if self.category_id else "Overall"
        return f"{self.user_id} {self.year}-{self.month:02d} {label} ₹{self.amount}"
