import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline

from generate_data import DATA, ROOT, SEED
from preprocessing.features import text_features


def train():
    frame = pd.read_csv(DATA / "train.csv", keep_default_na=False)
    model = make_pipeline(text_features(), RandomForestClassifier(
        n_estimators=150, class_weight="balanced_subsample", random_state=SEED))
    model.fit(frame.description, frame.category)
    joblib.dump(model, ROOT / "saved_models/classifier.joblib", compress=3)


if __name__ == "__main__":
    train()
