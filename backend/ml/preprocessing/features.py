import re

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion


def clean(text):
    return " ".join(re.findall(r"[a-z]{2,}", str(text).lower()))


def text_features():
    return FeatureUnion([
        ("words", TfidfVectorizer(preprocessor=clean)),
        ("fragments", TfidfVectorizer(preprocessor=clean, analyzer="char_wb", ngram_range=(3, 5))),
    ])


def anomaly_features(frame, medians, fallback):
    typical = frame.category.map(medians).fillna(fallback)
    return pd.DataFrame({"log_amount": np.log1p(frame.amount),
                         "log_ratio": np.log(frame.amount / typical)})


def forecast_features(series):
    if len(series) < 24:
        raise ValueError("At least 24 consecutive monthly totals required.")
    expected = pd.date_range(series.index[0], periods=len(series), freq="MS")
    if not series.index.equals(expected) or not np.isfinite(series).all():
        raise ValueError("Missing or invalid monthly observations.")
    # Append an empty target so the final feature row predicts the next month.
    values = series.reindex(expected.union([expected[-1] + pd.offsets.MonthBegin()]))
    features = pd.DataFrame(index=values.index)
    features["month"] = values.index.month
    features["time"] = np.arange(len(values))
    for lag in (1, 2, 3):
        features[f"lag{lag}"] = values.shift(lag)
    features["mean3"] = values.shift().rolling(3).mean()
    return features.iloc[3:], series.iloc[3:]
