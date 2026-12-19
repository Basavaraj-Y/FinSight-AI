"""Only load locally trained, trusted artifacts. Never cache user-fitted models."""
import json
from functools import lru_cache

import joblib
import pandas as pd
from django.conf import settings
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone
from rest_framework.exceptions import APIException, ValidationError
from sklearn.base import clone

from ml.preprocessing.features import anomaly_features, clean, forecast_features
from transactions.models import Category
from .models import PredictionHistory

ROOT = settings.BASE_DIR / "ml"
MIN_EXPENSES = 30
MIN_MONTHS = 24


class ModelUnavailable(APIException):
    status_code = 503
    default_detail = "ML artifact unavailable. Run the training and evaluation pipeline."


@lru_cache(maxsize=3)
def artifact(name):
    try:
        return joblib.load(ROOT / "saved_models" / f"{name}.joblib")
    except (OSError, ValueError, EOFError, KeyError, ImportError, AttributeError) as exc:
        raise ModelUnavailable() from exc


def metrics():
    try:
        return json.loads((ROOT / "evaluation/metrics.json").read_text())
    except (OSError, ValueError) as exc:
        raise ModelUnavailable() from exc


def record(user, kind, model, inputs, result, expense=None):
    PredictionHistory.objects.create(
        user=user, transaction=expense, prediction_type=kind, model_name=model,
        model_version="phase-6-v1", input_payload=inputs, output_payload=result,
    )
    return result


def classify(description):
    text = clean(description)
    if not text:
        raise ValidationError({"description": "Enter a description with English words."})
    model = artifact("classifier")
    vector = model[:-1].transform([text])
    if not vector.nnz:
        raise ValidationError({"description": "No recognized features. Select a category manually."})
    probabilities = model[-1].predict_proba(vector)[0]
    index = probabilities.argmax()
    try:
        category = Category.objects.get(kind="expense", name=model.classes_[index], is_system=True)
    except (Category.DoesNotExist, Category.MultipleObjectsReturned) as exc:
        raise ModelUnavailable() from exc
    return category, {"category": category.name, "category_id": category.pk,
                      "confidence": round(float(probabilities[index]), 4)}


def record_classification(user, description, result, expense=None):
    return record(user, "classification", "RandomForestClassifier",
                  {"description": description}, result, expense)


def anomaly(user, expense):
    rows = list(user.transactions.filter(
        transaction_type="expense", transaction_date__lt=expense.transaction_date
    ).order_by("-transaction_date", "-pk").values_list("category__name", "amount")[:1000])
    model, medians, fallback = artifact("anomaly_public_inr")
    personal = len(rows) >= MIN_EXPENSES
    if personal:
        history = pd.DataFrame(rows, columns=["category", "amount"])
        history["amount"] = history.amount.astype(float)
        medians = history.groupby("category").amount.median().to_dict()
        fallback = history.amount.median()
        model = clone(model).fit(anomaly_features(history, medians, fallback))

    name, amount = expense.category.name, float(expense.amount)
    reference = float(medians.get(name, fallback))
    point = pd.DataFrame({"category": [name], "amount": [amount]})
    score = -float(model.decision_function(anomaly_features(point, medians, fallback))[0])
    basis = name if name in medians else "all expenses"
    result = {
        "transaction_id": expense.pk, "status": "unusual" if score > 0 else "normal",
        "score": score, "source": "personal" if personal else "public_inr",
        "history_count": len(rows), "reference_median": round(reference, 2),
        "explanation": f"₹{amount:.2f} is {amount/reference:.2f} times the reference median "
                       f"of ₹{reference:.2f} for {basis}. The model uses amount and this ratio.",
        "warning": None if personal else
            f"Fewer than {MIN_EXPENSES} earlier expenses. Using a public INR sample.",
    }
    return record(user, "anomaly", "IsolationForest",
                  {"amount": str(expense.amount), "category": name,
                   "date": expense.transaction_date.isoformat()}, result, expense)


def forecast(user):
    current = pd.Timestamp(timezone.localdate().replace(day=1))
    months = pd.date_range(end=current - pd.offsets.MonthBegin(), periods=60, freq="MS")
    rows = user.transactions.filter(
        transaction_type="expense", transaction_date__gte=months[0].date(),
        transaction_date__lt=current.date(),
    ).order_by().annotate(month=TruncMonth("transaction_date")).values("month").annotate(
        total=Sum("amount"))
    totals = {pd.Timestamp(row["month"]): float(row["total"]) for row in rows}
    recent = []
    for month in reversed(months):
        if month not in totals:
            break
        recent.append(totals[month])
    count = len(recent)
    result = {"month": (current + pd.offsets.MonthBegin()).strftime("%Y-%m"),
              "currency": "INR", "history_months": count, "predicted_expenses": None}
    if count < MIN_MONTHS:
        result["warning"] = f"Need {MIN_MONTHS} consecutive expense months ending last month."
        return result

    series = pd.Series(recent[::-1], index=months[-count:])
    x, y = forecast_features(series)
    # Clone takes hyperparameters only. No synthetic spending values influence the fit.
    model = clone(artifact("forecast_synthetic"))
    model.fit(x.iloc[:-1], y - x.loc[y.index, "lag1"])
    # Bridge the incomplete current month before predicting next calendar month.
    for _ in range(2):
        row = x.iloc[[-1]]
        estimate = max(0.0, float(row.lag1.iloc[0] + model.predict(row)[0]))
        series.loc[row.index[0]] = estimate
        x, _ = forecast_features(series)
    result.update(predicted_expenses=round(estimate, 2), source="personal",
                  warning="Estimate only. The incomplete current month was also estimated.")
    return record(user, "forecast", "RandomForestRegressor",
                  {"first_month": months[-count].strftime("%Y-%m"),
                   "monthly_totals": recent[::-1]}, result)
