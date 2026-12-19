# FinSight AI

A personal finance web application for recording INR transactions, checking spending against monthly budgets and evaluating three machine learning models. Built with React, Django REST Framework, PostgreSQL and scikit-learn.

[Project report](output/pdf/FinSight-AI.pdf) · [API](docs/api_documentation.md) · [ML experiments](docs/ml_documentation.md) · [Testing](docs/testing.md) · [Deployment](docs/deployment.md)

![Dashboard with fictional transactions](docs/screenshots/dashboard.png)

## What works

- Register with email, sign in, edit a profile and sign out with refresh-token revocation.
- Enter, edit, search or delete transactions. Import a [sample CSV](docs/transactions_sample.csv) and inspect rejected rows.
- Omit an expense category for a model suggestion or choose one manually. Review and correct saved classifications.
- Compare monthly cash flow, category shares, savings and budget utilization. Check a specific expense for unusual spending.
- Display a personal forecast after 24 consecutive completed months of expenses. Compare saved estimates against recorded spending when the target month ends.

All ten development phases have been implemented and tested locally. The report includes fictional demonstration records. A new account starts empty.

## First setup

Run these commands from a checkout on macOS or Linux with Python 3.12. Model artifacts are local. Both startup options use the same preparation step. The first run needs internet access for packages and two public CSV sources.

```bash
python3.12 -m venv backend/.venv
source backend/.venv/bin/activate
python -m pip install -r backend/requirements.txt
python - <<'PY'
from pathlib import Path
import secrets
config = Path(".env")
if not config.exists():
    template = Path(".env.example").read_text()
    config.write_text(template.replace("DJANGO_SECRET_KEY=", "DJANGO_SECRET_KEY=" + secrets.token_urlsafe(48))
                              .replace("POSTGRES_PASSWORD=finsight", "POSTGRES_PASSWORD=" + secrets.token_urlsafe(30)))
    config.chmod(0o600)
PY
cd backend/ml
python generate_data.py
python train_classifier.py
python train_anomaly.py
python train_forecast.py
python evaluate_models.py
python -m unittest test_pipeline
cd ../..
```

Existing environment files are preserved. Set a unique signing key and matching database credentials. Keep the environment file, datasets and trained artifacts private. Load only trusted Joblib files.

## Option A · Docker Desktop

With Compose available, start the three services from the repository root.

```bash
docker compose --profile full up -d --build --wait
docker compose --profile full ps
curl -fsS http://127.0.0.1:8080/api/health/
```

Open [FinSight](http://127.0.0.1:8080). Nginx serves the compiled SPA and forwards API calls to Gunicorn. Django migrates PostgreSQL automatically. The database uses a named volume on port 5433. Stop the stack while preserving that volume with `docker compose --profile full down`.

## Option B · Local development

Use Node 22 and PostgreSQL. Set POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER and POSTGRES_PASSWORD in .env to match an existing database. For a Docker-only database use `docker compose up -d db` and set POSTGRES_PORT to 5433. The database role needs permission to create a temporary database for tests.

```bash
source backend/.venv/bin/activate
cd backend
python manage.py migrate
python manage.py check
python manage.py runserver
```

In a second terminal from the project root run

```bash
cd frontend
npm ci
npm run dev
```

Open [React](http://127.0.0.1:5173) and check [Django](http://127.0.0.1:8000/api/health/). Set VITE_API_BASE_URL in the root .env for a different API origin. Only variables prefixed VITE_ belong in the browser.

## Demonstration

1. Create a demonstration account. Import the [three-row example](docs/transactions_sample.csv) once. Select January 2026 to inspect it.
2. Add an expense with the description “Metro ticket” and leave category selection automatic. Open the saved row to inspect or correct the result.
3. Set an overall or category budget for the same month. Check the dashboard after changing the amount.
4. In AI Insights choose a saved expense to check. Look at the reference median and any fallback warning.
5. Open Expense Prediction. A short history should produce a warning. The separate synthetic benchmark illustrates past model errors.

## Evidence and scope

The classifier correctly labelled 30 of 43 held-out public expenses. The synthetic test was easier, at 95.17% accuracy. Real spending alerts have no verified anomaly labels. No data supports a claim of reliable personal forecasting accuracy yet. See the [evaluation report](backend/ml/evaluation/metrics.json) and [limitations](docs/ml_documentation.md).

The app is prepared for local demonstrations. Public hosting, live bank feeds, exchange-rate conversion and LSTM models are outside this release. Review [deployment requirements](docs/deployment.md) before processing real records on a shared server.

## Repository

| Location | Contents |
|---|---|
| [backend](backend/) | Django apps, migrations and tests |
| [backend/ml](backend/ml/) | Data preparation, training and evaluation |
| [frontend](frontend/) | React screens, Axios client and browser tests |
| [docs](docs/) | [Architecture](docs/architecture.md), [database](docs/database.md), [screenshots](docs/screenshots/), [development log](docs/development_log.md) and [checklist](docs/IMPLEMENTATION_CHECKLIST.md) |
