"""
Stores every model call so we can show history and never invent past results.

input_payload / output_payload are JSON snapshots of the request and response.
"""
from django.conf import settings
from django.db import models


class PredictionHistory(models.Model):
    class PredictionType(models.TextChoices):
        CLASSIFICATION = "classification", "Expense classification"
        ANOMALY = "anomaly", "Unusual spending"
        FORECAST = "forecast", "Expense forecast"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="predictions",
    )
    prediction_type = models.CharField(max_length=20, choices=PredictionType.choices)
    transaction = models.ForeignKey(
        "transactions.Transaction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="predictions",
    )
    input_payload = models.JSONField(default=dict)
    output_payload = models.JSONField(default=dict)
    model_name = models.CharField(max_length=80)
    model_version = models.CharField(max_length=40, default="untrained")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "prediction_history"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "prediction_type"]),
        ]

    def __str__(self):
        return f"{self.prediction_type} for user {self.user_id} at {self.created_at}"
