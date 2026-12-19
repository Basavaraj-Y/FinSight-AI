from django.contrib import admin

from .models import PredictionHistory


@admin.register(PredictionHistory)
class PredictionHistoryAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "prediction_type", "model_name", "model_version", "created_at")
    list_filter = ("prediction_type", "model_name")
    readonly_fields = ("input_payload", "output_payload", "created_at")
