from django.contrib import admin

from .models import MonthlyAnalytics


@admin.register(MonthlyAnalytics)
class MonthlyAnalyticsAdmin(admin.ModelAdmin):
    list_display = ("user", "year", "month", "total_income", "total_expense", "transaction_count")
    list_filter = ("year", "month")
