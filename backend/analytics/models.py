"""
Optional monthly snapshot table.

Live dashboard numbers can be computed with ORM aggregations. This table is
useful later if we cache monthly totals after imports or bulk edits.
"""
from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class MonthlyAnalytics(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="monthly_analytics",
    )
    year = models.PositiveIntegerField(validators=[MinValueValidator(2000)])
    month = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
    )
    total_income = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_expense = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    transaction_count = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "monthly_analytics"
        ordering = ["-year", "-month"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "year", "month"],
                name="unique_user_month_analytics",
            ),
        ]

    @property
    def net_balance(self):
        return self.total_income - self.total_expense

    def __str__(self):
        return f"{self.user_id} {self.year}-{self.month:02d}"
