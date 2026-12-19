import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest

from generate_data import DATA, ROOT, SEED
from preprocessing.features import anomaly_features


def split(name):
    frame = pd.read_csv(DATA / f"{name}.csv", parse_dates=["date"])
    cutoff = frame.date.iloc[int(.8 * len(frame))]
    return frame[frame.date < cutoff], frame[frame.date >= cutoff]


def train():
    for name in ("public_inr", "synthetic"):
        history, _ = split(name)
        medians = history.groupby("category").amount.median().to_dict()
        fallback = history.amount.median()
        model = IsolationForest(n_estimators=150, contamination=.02, random_state=SEED)
        model.fit(anomaly_features(history, medians, fallback))
        joblib.dump((model, medians, fallback), ROOT / f"saved_models/anomaly_{name}.joblib")


if __name__ == "__main__":
    train()
