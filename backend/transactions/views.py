from django.db.models import Q
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .csv_import import import_transactions
from .models import Category
from .serializers import (
    CategorySerializer, HistoryFilters, TransactionSerializer, UploadSerializer,
)


class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    lookup_value_regex = "[0-9]{1,18}"

    def get_queryset(self):
        return self.request.user.transactions.select_related("category").order_by(
            "-transaction_date", "-created_at", "-pk"
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def filter_queryset(self, queryset):
        if self.action != "list":
            return queryset
        filters = HistoryFilters(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        values = filters.validated_data
        if search := values.get("search"):
            queryset = queryset.filter(
                Q(description__icontains=search) | Q(notes__icontains=search)
            )
        fields = {
            "transaction_type": "transaction_type",
            "category": "category_id",
            "date_from": "transaction_date__gte",
            "date_to": "transaction_date__lte",
        }
        return queryset.filter(**{field: values[key] for key, field in fields.items() if key in values})

    @action(detail=False)
    def categories(self, request):
        return Response(CategorySerializer(Category.objects.all(), many=True).data)

    @action(detail=False, methods=["post"], url_path="import", serializer_class=UploadSerializer)
    def import_csv(self, request):
        upload = self.get_serializer(data=request.data)
        upload.is_valid(raise_exception=True)
        report = import_transactions(upload.validated_data["file"], request.user)
        return Response(report, status=200 if report["imported"] else 400)
