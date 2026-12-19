"""Run after generation and training with python -m unittest test_pipeline."""
import unittest

import numpy as np
import pandas as pd

import evaluate_models as evaluate
from generate_data import DATA, TEMPLATES, synthetic
from preprocessing.features import forecast_features
from train_anomaly import split


class PipelineTests(unittest.TestCase):
    def test_generated_data(self):
        demo = synthetic()
        stored = pd.read_csv(DATA / "synthetic.csv", parse_dates=["date"])
        pd.testing.assert_frame_equal(demo, stored, check_dtype=False)
        self.assertTrue(stored.amount.gt(0).all())
        self.assertEqual(set(stored.category), set(TEMPLATES))

    def test_groups_and_predictions(self):
        train, test = [pd.read_csv(DATA / f"{key}.csv", keep_default_na=False)
                       for key in ("train", "test")]
        self.assertFalse(set(train.description) & set(test.description))
        self.assertEqual(set(test.source), {"public_inr", "synthetic"})
        model = evaluate.load("classifier")
        self.assertEqual(set(model.classes_), set(TEMPLATES))
        probs = model.predict_proba(["metro ticket", "pizza delivery"])
        np.testing.assert_allclose(probs.sum(axis=1), 1)

    def test_anomaly_split(self):
        for name in ("synthetic", "public_inr"):
            train, test = split(name)
            self.assertLess(train.date.max(), test.date.min())
            self.assertTrue(np.isfinite(evaluate.anomalies(name)["max_score"]))

    def test_forecast_uses_only_history(self):
        series = pd.Series(np.arange(36.), index=pd.date_range("2020-01-01", periods=36, freq="MS"))
        before, _ = forecast_features(series)
        series.iloc[-1] += 500
        after, _ = forecast_features(series)
        pd.testing.assert_frame_equal(before.iloc[:-1], after.iloc[:-1])
        self.assertEqual(after.iloc[-1].lag1, series.iloc[-1])
        for invalid in (series.iloc[:12], series.drop(series.index[10])):
            with self.assertRaises(ValueError):
                forecast_features(invalid)

    def test_forecast_models(self):
        for name in ("synthetic", "us_pce"):
            self.assertTrue(np.isfinite(evaluate.forecast(name)["next_estimate"]))
