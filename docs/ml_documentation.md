# FinSight ML data and experiments

From the repository root, using the Phase 1 virtual environment:

```bash
source backend/.venv/bin/activate
cd backend/ml
python generate_data.py
```

The first run downloads two public files. Further runs use the raw cache.
SHA-256 checks pin the CSV contents. Raw data, derived CSVs and models stay
local because notes and fitted vocabularies may contain personal information.
Never upload them or import them into a user's ledger automatically.

## Sources

- [My expenses data](https://www.kaggle.com/datasets/tharunprabu/my-expenses-data)
  by tharunprabu, CC0 per Kaggle. Self-reported, independently unverified.
  From 277 records retain 230 INR expenses (November 2021 to March 2022),
  excluding income and one USD row. No account fields retained. Source
  categories are mapped in generate_data.py. Social Life to Entertainment,
  Household to Other and similar mappings are approximate. Missing notes
  remain available for amount analysis but are excluded from classification.
- [GitHub Rdatasets economics](https://github.com/vincentarelbundock/Rdatasets/blob/master/csv/ggplot2/economics.csv)
  mirrors the [ggplot2 economics series](https://ggplot2.tidyverse.org/reference/economics.html).
  Use only date and [BEA personal consumption expenditures via FRED](https://fred.stlouisfed.org/series/PCE).
  This historical snapshot covers July 1967 to April 2015 in billions of US
  dollars at an annual rate. It is a separate national benchmark, unsuitable
  for predicting an individual's INR expenses.
- Synthetic INR ledger generated with seed 42, 96 months, nine expense
  categories and 5,568 fictional payments. Amounts follow category-specific
  lognormal distributions with drift and occasional injected sixfold spikes.
  Repeated vocabulary and regular purchase counts make this an easy simulation.

## Preparation

Generated files in datasets/generated include public_inr.csv, synthetic.csv,
us_pce.csv and classifier train.csv and test.csv. Lowercase English letters
only, removing numbers and punctuation, limits support for multilingual notes.
GroupShuffleSplit holds out 20% of distinct cleaned descriptions across both
sources together. Individual words may recur. Fit word and character TF-IDF
only on training descriptions. Forecasts and anomalies use time splits instead.

## Train, evaluate and verify

Continue in backend/ml after generating data.

```bash
python train_classifier.py
python train_anomaly.py
python train_forecast.py
python evaluate_models.py
python -m unittest test_pipeline -v
```

The run used NumPy 2.5.5, pandas 2.3.3, scikit-learn 1.10.0 and Joblib 1.6.0.
Use the same versions for reproducibility. Retrain locally before loading artifacts.
Only load trusted files. Five artifacts in saved_models cover three algorithms.

### Expense classification

The Random Forest learns from word and character TF-IDF features with
balanced class weights. Preprocess incoming descriptions with
preprocessing.features.clean before calling predict or predict_proba.
Class probabilities are uncalibrated. The public holdout contains just five
true categories. Macro averaging gives each observed or predicted class equal
weight, counting undefined metrics as zero.

| Holdout | Rows | Accuracy | Macro precision | Macro recall | Macro F1 |
|---|---:|---:|---:|---:|---:|
| Public INR | 43 | 69.77% | 51.06% | 41.45% | 43.38% |
| Synthetic | 1202 | 95.17% | 98.68% | 98.56% | 98.53% |

Food accounts for 25 of 43 public examples. The model got 30 right overall.
Shared templates inflate synthetic scores. More independently labelled users
and rare categories are needed before production use.

### Unusual spending

Isolation Forest fits each ledger separately on its earliest roughly 80%,
keeping equal timestamps together. Inputs are log amount and log ratio to the
training category median, with overall training median as fallback. A 2% training
contamination assumption sets the threshold. Negative decision function values
are flagged. Reported scores reverse the sign so positive means unusual.

Two of 46 public test payments were flagged. No ground truth exists for them.
On synthetic data 24 of 25 injected spikes were detected among 37 alerts
(64.86% precision, 96% recall). These are spending alerts, never evidence of fraud.

### Monthly forecasting

For each series separately, Random Forest regression predicts change from
last month using calendar month, time index, three previous totals and their
mean. Add the previous total to the predicted change and clip at zero.
The first 80% of eligible months train a fixed model. Each later one-step
estimate uses only actual months available by then. The baseline repeats the
previous month. The preparation function rejects gaps and fewer than 24 months.
The public INR log is too short to support personal forecasting.

| Series | Test months | Forest MAE | Baseline MAE | Forest RMSE | Baseline RMSE |
|---|---:|---:|---:|---:|---:|
| Synthetic INR | 19 | 6280.53 | 7274.05 | 8116.69 | 8405.23 |
| US PCE, USD billions | 115 | 30.02 | 39.69 | 42.53 | 47.23 |

MAE measures average absolute error. RMSE gives large misses more weight.
Next estimates refer to the month after each historical series ends.
Neither experiment establishes personal forecasting accuracy.

See [metrics](../backend/ml/evaluation/metrics.json) and the monthly comparisons
for [synthetic spending](../backend/ml/evaluation/synthetic_forecast.csv)
and [US spending](../backend/ml/evaluation/us_pce_forecast.csv).

## Phase 6 inference

The service caches three trusted local artifacts per Django process. It uses
the trained classifier for suggestions. Confidence is the forest's vote-based
probability estimate and may be misleading for unfamiliar descriptions.

For anomaly detection, fewer than 30 earlier expenses triggers a labelled
public INR fallback. Otherwise fit a fresh clone on the most recent 1,000
expenses strictly before the target date. Same-day and future spending are
excluded. The median comparison provides context for the score.

Forecasting requires at least 24 consecutive completed months ending last
month, with at least one expense per month. A missing month breaks the series
because zero spending and unrecorded spending cannot be distinguished.
Use up to 60 months. Clone the synthetic forest configuration and fit only
the current user's changes. Estimate the incomplete month, then use that
estimate to reach next month. Offline one-step metrics do not measure this
two-step personal forecast. The national model is never used for personal data.

These thresholds are engineering defaults. Personalized models are fitted
synchronously and discarded after each request. This avoids sharing fitted
state across users but adds latency. Revisit caching before high-volume use.
