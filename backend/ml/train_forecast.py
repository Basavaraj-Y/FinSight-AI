import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from generate_data import DATA, ROOT, SEED
from preprocessing.features import forecast_features


def split(name):
    frame = pd.read_csv(DATA / f"{name}.csv", parse_dates=["date"], index_col="date")
    if name == "synthetic":
        totals = frame.amount.resample("MS").sum(min_count=1).round(2)
    else:
        totals = frame.pce
    features, targets = forecast_features(totals)
    return features, targets, int(.8 * len(targets))


def train():
    for name in ("synthetic", "us_pce"):
        x, y, cut = split(name)
        # Learn changes to allow spending levels outside the training range.
        change = y - x.loc[y.index, "lag1"]
        model = RandomForestRegressor(n_estimators=150, min_samples_leaf=4, random_state=SEED)
        model.fit(x.iloc[:cut], change.iloc[:cut])
        joblib.dump(model, ROOT / f"saved_models/forecast_{name}.joblib")


if __name__ == "__main__":
    train()
