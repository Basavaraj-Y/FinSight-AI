"""Live, account-scoped aggregates. Missing months have zero recorded activity."""
from calendar import monthrange
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from django.db.models import Count, F, Q, Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from transactions.serializers import TransactionSerializer


def period(request):
    value = request.query_params.get("month", timezone.localdate().isoformat()[:7])
    try:
        start = date.fromisoformat(value + "-01")
        if start.year < 2 or start.isoformat()[:7] != value:
            raise ValueError
    except ValueError:
        raise serializers.ValidationError({"month": "Use YYYY-MM."})
    return start


def earlier(start, offset):
    year, month = divmod(start.year * 12 + start.month - 1 - offset, 12)
    return date(year, month + 1, 1)


def end(start):
    return start.replace(day=monthrange(start.year, start.month)[1])


def percent(value, base):
    if not base:
        return None
    return (100 * value / base).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)


def totals(query):
    return query.annotate(
        income=Sum("amount", filter=Q(transaction_type="income"), default=0),
        expense=Sum("amount", filter=Q(transaction_type="expense"), default=0),
        count=Count("pk"),
    )


def series(user, start, length):
    rows = user.transactions.filter(transaction_date__range=(earlier(start, length-1), end(start)))
    grouped = totals(rows.order_by().values(period=TruncMonth("transaction_date")))
    lookup = {row["period"]: row for row in grouped}
    result = []
    for offset in reversed(range(length)):
        month = earlier(start, offset)
        row = lookup.get(month, {})
        income, expense = row.get("income", Decimal(0)), row.get("expense", Decimal(0))
        net = income - expense
        result.append(dict(month=month.isoformat()[:7], income=income, expense=expense,
                           balance=net, rate=percent(net, income), count=row.get("count", 0)))
    return result


def spending(user, start):
    rows = user.transactions.filter(transaction_date__range=(start, end(start)),
                                    transaction_type="expense")
    return list(rows.values("category_id", name=F("category__name")).annotate(
        value=Sum("amount"), count=Count("pk")).order_by("-value", "name"))


def limits(user, start, categories):
    amounts = {row["category_id"]: row["value"] for row in categories}
    amounts[None] = sum(amounts.values(), Decimal(0))
    caps = user.budgets.filter(year=start.year, month=start.month).select_related(
        "category").order_by(F("category_id").asc(nulls_first=True))
    result = []
    for cap in caps:
        spent = amounts.get(cap.category_id, Decimal(0))
        result.append(dict(id=cap.pk, name=cap.category.name if cap.category else "Overall",
                           amount=cap.amount, spent=spent, remaining=cap.amount - spent,
                           utilization=percent(spent, cap.amount), exceeded=spent > cap.amount))
    return result


@api_view(["GET"])
def summary(request):
    start, user = period(request), request.user
    previous, current = series(user, start, 2)
    history = user.transactions.filter(transaction_date__lte=end(start))
    amounts = history.aggregate(
        income=Sum("amount", filter=Q(transaction_type="income"), default=0),
        expense=Sum("amount", filter=Q(transaction_type="expense"), default=0))
    recent = history.filter(transaction_date__gte=start).select_related("category").order_by(
        "-transaction_date", "-created_at", "-pk")[:5]
    return Response(dict(current=current, previous=previous, currency="INR",
                         ledger_balance=amounts["income"] - amounts["expense"],
                         recent=TransactionSerializer(recent, many=True).data))


@api_view(["GET"])
def monthly(request):
    start = period(request)
    length = serializers.IntegerField(min_value=1, max_value=36).run_validation(
        request.query_params.get("months", 12))
    data = series(request.user, start, length)
    forecasts = request.user.predictions.filter(
        prediction_type="forecast", output_payload__month__in=[row["month"] for row in data]
    ).order_by("-created_at", "-pk").values_list("output_payload", flat=True)
    predictions = {}
    for item in forecasts:
        predictions.setdefault(item["month"], item.get("predicted_expenses"))
    for row in data:
        row["predicted"] = predictions.get(row["month"])
    return Response(data)


@api_view(["GET"])
def categories(request):
    start = period(request)
    rows = spending(request.user, start)
    total = sum((r["value"] for r in rows), Decimal(0))
    for row in rows:
        row["share"] = percent(row["value"], total)
    return Response(dict(categories=rows, budgets=limits(request.user, start, rows)))


@api_view(["GET"])
def insights(request):
    start, user = period(request), request.user
    previous, current = series(user, start, 2)
    rows = spending(user, start)
    change = current["expense"] - previous["expense"]
    # PostgreSQL DISTINCT ON keeps only the latest check for each unchanged expense.
    checks = user.predictions.filter(
        prediction_type="anomaly", transaction__user=user,
        transaction__transaction_type="expense",
        transaction__transaction_date__range=(start, end(start)),
        created_at__gte=F("transaction__updated_at"),
    ).select_related("transaction").order_by(
        "transaction_id", "-created_at", "-pk").distinct("transaction_id")
    alerts = []
    checked = 0
    for check in checks:
        checked += 1
        output = check.output_payload
        if output.get("status") == "unusual":
            alerts.append(dict(transaction_id=check.transaction_id,
                               description=check.transaction.description,
                               amount=check.transaction.amount, checked_at=check.created_at,
                               explanation=output.get("explanation"), warning=output.get("warning"),
                               score=output.get("score")))
    alerts.sort(key=lambda item: item["checked_at"], reverse=True)
    return Response(dict(
        top_category=rows[0] if rows else None,
        top_share=percent(rows[0]["value"], current["expense"]) if rows else None,
        expense_change=change if previous["count"] and current["count"] else None,
        change_percent=percent(change, previous["expense"]) if current["count"] else None,
        checked=checked, alerts=alerts,
    ))
