from django.db import migrations

from transactions.default_categories import EXPENSE_CATEGORIES, INCOME_CATEGORIES


def seed_categories(apps, schema_editor):
    Category = apps.get_model("transactions", "Category")
    rows = [
        Category(name=name, slug=slug, kind="expense", is_system=True)
        for slug, name in EXPENSE_CATEGORIES
    ] + [
        Category(name=name, slug=slug, kind="income", is_system=True)
        for slug, name in INCOME_CATEGORIES
    ]
    Category.objects.bulk_create(rows)


def unseed_categories(apps, schema_editor):
    Category = apps.get_model("transactions", "Category")
    Category.objects.filter(is_system=True).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("transactions", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_categories, unseed_categories),
    ]
