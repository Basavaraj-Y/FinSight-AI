import json

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, classification_report,
                             mean_absolute_error, mean_squared_error)

from generate_data import DATA, ROOT
from preprocessing.features import anomaly_features
import train_anomaly
import train_forecast

OUT = ROOT / "evaluation"


def load(name):
    return joblib.load(ROOT / f"saved_models/{name}.joblib")


def classify():
    model = load("classifier")
    test = pd.read_csv(DATA / "test.csv", keep_default_na=False)
    results = {}
    for name, subset in test.groupby("source"):
        actual = subset.category
        pred = model.predict(subset.description)
        report = classification_report(actual, pred, zero_division=0, output_dict=True)
        results[name] = {"rows": len(actual), "accuracy": accuracy_score(actual, pred),
                         "majority_share": actual.value_counts(normalize=True).max(),
                         "report": report}
    return results


def anomalies(name):
    model, medians, fallback = load(f"anomaly_{name}")
    history, test = train_anomaly.split(name)
    x = anomaly_features(test, medians, fallback)
    scores = -model.decision_function(x)
    flags = scores > 0
    result = {"train": len(history), "test": len(test), "flagged": int(flags.sum()),
              "max_score": float(scores.max())}
    if name == "synthetic":
        result["injected_spikes"] = classification_report(
            test.injected, flags, output_dict=True, zero_division=0)["True"]
    return result


def errors(actual, pred):
    return {"mae": mean_absolute_error(actual, pred),
            "rmse": float(np.sqrt(mean_squared_error(actual, pred)))}


def forecast(name):
    model = load(f"forecast_{name}")
    x, y, cut = train_forecast.split(name)
    test = x.iloc[cut:]
    baseline = test.lag1
    pred = (baseline + model.predict(test)).clip(lower=0)
    actual = y.iloc[cut:]
    pd.DataFrame({"actual": actual, "predicted": pred.iloc[:-1],
                  "last_month": baseline.iloc[:-1]}).to_csv(
        OUT / f"{name}_forecast.csv", index_label="month", float_format="%.2f")
    return {"train": cut, "test": len(actual), "forest": errors(actual, pred.iloc[:-1]),
            "baseline": errors(actual, baseline.iloc[:-1]),
            "next_month": str(pred.index[-1].date()), "next_estimate": round(pred.iloc[-1], 2)}


if __name__ == "__main__":
    metrics = {"classification": classify(),
               "anomaly": {k: anomalies(k) for k in ("public_inr", "synthetic")},
               "forecast": {k: forecast(k) for k in ("synthetic", "us_pce")}}
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2, allow_nan=False) + "\n")
    for k, v in metrics["classification"].items():
        print(k, v["rows"], v["accuracy"], v["majority_share"], v["report"]["macro avg"])
    print(metrics["anomaly"], metrics["forecast"])
