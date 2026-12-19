"""Prepare public data and a fictional INR ledger. Run from backend/ml."""
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from preprocessing.features import clean

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "datasets/raw"
DATA = ROOT / "datasets/generated"
SEED = 42
SOURCES = {
    "expenses.zip": (
        "https://api.kaggle.com/v1/datasets/download/tharunprabu/my-expenses-data",
        "b7e5cc0bca39f51fe6de8ae64a95edd78e71bdecb88952860385b10ea092e090"),
    "economics.csv": (
        "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/ggplot2/economics.csv",
        "4d31c9d81990272ab66ecf263d510c8ff51a744cba958c31ad823e3328a464fb"),
}
# Median rupees, purchases per month and synthetic description vocabulary.
TEMPLATES = {
    "Food": (180, 22, "lunch dinner grocery pizza breakfast biryani coffee snacks"),
    "Rent": (9500, 1, "lease landlord rent tenancy apartment accommodation hostel flat"),
    "Shopping": (890, 5, "shoes apparel clothing furniture jeans electronics fashion watch"),
    "Transport": (120, 16, "metro cab petrol bus auto taxi train fuel"),
    "Utilities": (580, 4, "electricity broadband mobile gas water recharge wifi power"),
    "Entertainment": (340, 3, "movie streaming concert cinema music gaming theatre bowling"),
    "Healthcare": (520, 2, "pharmacy clinic doctor dental hospital medicine bloodtest checkup"),
    "Education": (750, 2, "course tuition textbook exam college workshop school training"),
    "Other": (290, 3, "donation gift charity repair postage courier laundry service"),
}


def source(name):
    url, expected = SOURCES[name]
    path = RAW / name
    if not path.exists():
        with urlopen(url, timeout=45) as response:
            path.write_bytes(response.read())
    data = path.read_bytes()
    if name.endswith(".zip"):
        with ZipFile(io.BytesIO(data)) as archive:
            data = archive.read("expense_data_1.csv")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected snapshot of {name}. Review the source before updating.")
    return pd.read_csv(io.BytesIO(data))



def public_ledger():
    raw = source("expenses.zip")
    frame = raw[(raw["Income/Expense"] == "Expense") & (raw.Currency == "INR")]
    mapping = {"Apparel": "Shopping", "Beauty": "Shopping", "Education": "Education",
               "Food": "Food", "Transportation": "Transport", "Gift": "Other",
               "Other": "Other", "Self-development": "Education", "Social Life": "Entertainment",
               "Household": "Other"}
    return pd.DataFrame({
        "date": pd.to_datetime(frame.Date, format="%m/%d/%Y %H:%M"),
        "description": frame.Note.fillna("").map(clean),
        "category": frame.Category.map(mapping), "amount": frame.INR, "source": "public_inr",
    }).sort_values("date", kind="stable").reset_index(drop=True)


def synthetic():
    rng = np.random.default_rng(SEED)
    rows = []
    for i, month in enumerate(pd.date_range("2018-01-01", periods=96, freq="MS")):
        for category, (median, count, words) in TEMPLATES.items():
            for _ in range(count):
                date = month.replace(day=int(rng.integers(1, month.days_in_month + 1)))
                word = rng.choice(words.split())
                suffix = rng.choice(["payment", "online", "store", "bill", "monthly", "upi"])
                spike = rng.random() < .015
                amount = median * (1 + i * .003) * rng.lognormal(0, .32) * (6 if spike else 1)
                rows.append((date, f"{word} {suffix}", category, round(amount, 2), spike, "synthetic"))
    return pd.DataFrame(rows, columns=["date", "description", "category", "amount", "injected", "source"]
                        ).sort_values("date", kind="stable").reset_index(drop=True)


def prepare():
    RAW.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    real, demo = public_ledger(), synthetic()
    for ledger in (real, demo):
        if ledger.category.isna().any() or not ledger.amount.gt(0).all():
            raise ValueError("Invalid category or amount")
        ledger.to_csv(DATA / f"{ledger.source.iloc[0]}.csv", index=False)
    # Split unique descriptions together, across both sources.
    combined = pd.concat([real, demo], ignore_index=True)
    combined = combined[combined.description != ""]
    split = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED)
    train, test = next(split.split(combined, groups=combined.description))
    for label, indices in [("train", train), ("test", test)]:
        combined.iloc[indices].to_csv(DATA / f"{label}.csv", index=False)
    pce = source("economics.csv")[["date", "pce"]]
    pce.to_csv(DATA / "us_pce.csv", index=False)
    print(f"Public INR: {len(real)}, synthetic: {len(demo)}, US months: {len(pce)}")
    print(f"Classification train: {len(train)}, test: {len(test)}")


if __name__ == "__main__":
    prepare()
