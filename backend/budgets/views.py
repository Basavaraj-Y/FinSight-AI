from django.core.exceptions import ValidationError as ModelError
from django.db import IntegrityError, transaction
from rest_framework import serializers, viewsets
from rest_framework.routers import SimpleRouter

from transactions.models import Category
from .models import Budget


class BudgetSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.filter(kind="expense"), allow_null=True, required=False
    )
    category_name = serializers.CharField(source="category.name", default="Overall", read_only=True)

    class Meta:
        model = Budget
        fields = ("id", "year", "month", "category", "category_name", "amount")
        # The model validates unique limits with the authenticated owner attached.
        validators = []

    def save(self, **kwargs):
        try:
            with transaction.atomic():
                return super().save(**kwargs)
        except ModelError as error:
            raise serializers.ValidationError(error.message_dict)
        except IntegrityError:
            raise serializers.ValidationError("A limit already exists for that month.")


class BudgetViewSet(viewsets.ModelViewSet):
    serializer_class = BudgetSerializer

    def get_queryset(self):
        return self.request.user.budgets.select_related("category").order_by("-year", "-month", "pk")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


router = SimpleRouter()
router.register("", BudgetViewSet, basename="budget")
urlpatterns = router.urls
