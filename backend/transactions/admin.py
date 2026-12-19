from django.contrib import admin

from .models import Category, Transaction


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "slug", "is_system")
    list_filter = ("kind", "is_system")
    search_fields = ("name", "slug")


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "transaction_type",
        "amount",
        "category",
        "transaction_date",
        "payment_method",
    )
    list_filter = ("transaction_type", "payment_method", "category")
    search_fields = ("description", "user__email")
    date_hierarchy = "transaction_date"
