from django.db import transaction
from rest_framework import serializers

from ai_engine import services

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
            "created_at", "updated_at", "is_ai_classified", "ai_confidence", "user_corrected_category",
        )
        read_only_fields = (
            "user", "created_at", "updated_at", "is_ai_classified", "ai_confidence",
            "user_corrected_category",
        )
        extra_kwargs = {"category": {"required": False}}

    @transaction.atomic
    def create(self, validated_data):
        prediction = None
        if "category" not in validated_data:
            category, prediction = services.classify(validated_data["description"])
            validated_data.update(category=category, is_ai_classified=True,
                                  ai_confidence=prediction["confidence"])
        expense = super().create(validated_data)
        if prediction:
            services.record_classification(expense.user, expense.description, prediction, expense)
        return expense

    def update(self, instance, validated_data):
        category = validated_data.get("category")
        if instance.is_ai_classified and category and category.pk != instance.category_id:
            validated_data.update(is_ai_classified=False, ai_confidence=None,
                                  user_corrected_category=True)
        elif instance.is_ai_classified and validated_data.get("description", instance.description) != instance.description:
            validated_data.update(is_ai_classified=False, ai_confidence=None)
        return super().update(instance, validated_data)

    def validate(self, attrs):
        # PATCH can change either side of the category/type pair independently.
        category = attrs.get("category", getattr(self.instance, "category", None))
        kind = attrs.get("transaction_type", getattr(self.instance, "transaction_type", None))
        if category is None:
            if kind == "expense" and self.instance is None:
                return attrs
            raise serializers.ValidationError({"category": "Select a category for income."})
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
