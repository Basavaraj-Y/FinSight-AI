from rest_framework import serializers

from .models import Category, Transaction


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "kind", "slug")


class TransactionSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Transaction
        fields = (
            "id", "user", "description", "amount", "transaction_type", "category",
            "category_name", "transaction_date", "payment_method", "notes",
            "created_at", "updated_at",
        )
        read_only_fields = ("user", "created_at", "updated_at")

    def validate(self, attrs):
        # PATCH can change either side of the category/type pair independently.
        category = attrs.get("category", getattr(self.instance, "category", None))
        kind = attrs.get("transaction_type", getattr(self.instance, "transaction_type", None))
        if category.kind != kind:
            raise serializers.ValidationError({"category": "Must match transaction_type."})
        return attrs


class HistoryFilters(serializers.Serializer):
    search = serializers.CharField(required=False, allow_blank=True, max_length=255)
    transaction_type = serializers.ChoiceField(Transaction.Type.choices, required=False)
    category = serializers.IntegerField(min_value=1, max_value=2**63 - 1, required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)

    def validate(self, attrs):
        if "date_from" in attrs and "date_to" in attrs and attrs["date_from"] > attrs["date_to"]:
            raise serializers.ValidationError({"date_to": "Cannot be earlier than date_from."})
        return attrs


class UploadSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self, file):
        if file.size > 1024 * 1024:
            raise serializers.ValidationError("Maximum CSV size is 1 MiB.")
        return file
