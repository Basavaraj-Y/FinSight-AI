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
