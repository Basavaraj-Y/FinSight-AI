from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import services


class DescriptionInput(serializers.Serializer):
    description = serializers.CharField(max_length=255)


class ExpenseInput(serializers.Serializer):
    transaction_id = serializers.IntegerField(min_value=1, max_value=2**63 - 1)


@api_view(["POST"])
def classify(request):
    data = DescriptionInput(data=request.data)
    data.is_valid(raise_exception=True)
    description = data.validated_data["description"]
    _, result = services.classify(description)
    return Response(services.record_classification(request.user, description, result))


@api_view(["POST"])
def detect_anomalies(request):
    data = ExpenseInput(data=request.data)
    data.is_valid(raise_exception=True)
    expense = get_object_or_404(
        request.user.transactions.select_related("category"),
        pk=data.validated_data["transaction_id"], transaction_type="expense",
    )
    return Response(services.anomaly(request.user, expense))


@api_view(["GET"])
def forecast(request):
    return Response(services.forecast(request.user))


@api_view(["GET"])
def model_metrics(request):
    return Response(services.metrics())
