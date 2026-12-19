# FinSight AI

A personal finance web application for recording INR transactions, checking spending against monthly budgets and evaluating three machine learning models. Built with React, Django REST Framework, PostgreSQL and scikit-learn.

[Installation guide](docs/installation.md) · [Project report](output/pdf/FinSight-AI.pdf) · [API](docs/api_documentation.md) · [ML experiments](docs/ml_documentation.md) · [Testing](docs/testing.md) · [Deployment](docs/deployment.md)

![Dashboard with fictional transactions](docs/screenshots/dashboard.png)

## What works

- Register with email, sign in, edit a profile and sign out with refresh-token revocation.
- Enter, edit, search or delete transactions. Import a [sample CSV](docs/transactions_sample.csv) and inspect rejected rows.
- Omit an expense category for a model suggestion or choose one manually. Review and correct saved classifications.
- Compare monthly cash flow, category shares, savings and budget utilization. Check a specific expense for unusual spending.
- Display a personal forecast after 24 consecutive completed months of expenses. Compare saved estimates against recorded spending when the target month ends.

All ten development phases have been implemented and tested locally. The report includes fictional demonstration records. A new account starts empty.

## Project overview

FinSight AI helps an individual understand where money went, compare actual expenses with a plan and review predictions against recorded outcomes. It supports Indian rupees and uses the Asia/Kolkata calendar for monthly reporting. The ledger starts with the entries you provide. There is no bank connection or automatic opening balance.

### How it works

1. React sends authenticated requests to Django REST Framework. Registration uses email and a hashed password. Axios renews expired access tokens and retries a request once.
2. Django validates transaction amounts, dates and categories. It assigns the signed-in owner and stores amounts as exact decimal values in PostgreSQL. CSV imports reuse this validation and return row-level errors.
3. Database queries group transactions by month and category. The dashboard displays net savings, cumulative ledger balance, cash flow, recent transactions and budget overruns.
4. The ML service loads locally trained models. Prediction history preserves the original result when a user corrects an expense category. Personal results are displayed separately from offline benchmark scores.

```mermaid
flowchart LR
    User[Browser] --> UI[React and Recharts]
    UI -->|JSON and JWT| API[Django REST API]
    API --> DB[(PostgreSQL)]
    API --> ML[scikit-learn service]
    ML -->|Prediction history| DB
    Sources[Public and synthetic data] --> Train[Offline training]
    Train -->|Joblib artifacts| ML
```

### Technology stack

| Layer | Components |
|---|---|
| Web interface | React 19, JavaScript, Vite, Tailwind CSS, React Router, Recharts, Axios |
| API and authentication | Python 3.12, Django, Django REST Framework, SimpleJWT |
| Storage | PostgreSQL, Django ORM, psycopg |
| Data and models | pandas, NumPy, scikit-learn, Joblib |
| Deployment | Docker Compose, Nginx, Gunicorn |
| Verification | Django tests, Python unittest, Playwright Core with Chrome |

### Machine learning

| Task | Method | Interpretation |
|---|---|---|
| Expense classification | Word and character TF-IDF with Random Forest | Suggests one of nine expense categories. The user can override it. |
| Unusual spending | Isolation Forest with log amount and ratio to a historical median | Uses a labelled public fallback until 30 prior expenses exist. An alert alone cannot confirm fraud. |
| Monthly forecast | Random Forest regression on lagged spending, changes and calendar features | Requires 24 consecutive completed expense months. Estimates the incomplete month before projecting the next one. |

The pipeline uses 230 public INR expenses, 5,568 fictional INR expenses and a separate 574-month US national spending series. The national series is used only for benchmarking. [Dataset sources, licenses and evaluation details](docs/ml_documentation.md) explain the split strategy and limitations.

### Application screens

| Transaction history | Spending limits |
|---|---|
| ![Transactions](docs/screenshots/transactions.png) | ![Budgets](docs/screenshots/budgets.png) |
| **AI insights** | **Expense prediction** |
| ![AI insights](docs/screenshots/insights.png) | ![Expense prediction](docs/screenshots/prediction.png) |

The screenshots use fictional data generated in an isolated test database.

## Getting started

Install Git and Python 3.12, then choose Docker Compose or Node.js 22 with PostgreSQL. Follow the **[installation guide](docs/installation.md)** to create the environment, install dependencies, generate the signing key and train the required models. These steps are necessary on a new checkout.

```bash
git clone https://github.com/Basavaraj-Y/FinSight-AI.git
cd FinSight-AI
```

After [preparing the models](docs/installation.md#2-prepare-python-configuration-and-models), start the packaged application with

```bash
docker compose --profile full up -d --build --wait
```

Open [FinSight on port 8080](http://127.0.0.1:8080). For development use [the local server instructions](docs/installation.md#3b-run-with-local-development-servers). Both options require a new account on a fresh database.

## API and tests

| Route group | Purpose |
|---|---|
| `/api/auth/` | Registration, sign-in, token refresh, logout and profile |
| `/api/transactions/` | Ledger CRUD, filters, categories and CSV upload |
| `/api/budgets/` | Overall and category limits |
| `/api/analytics/` | Summary, monthly series, category breakdown and insights |
| `/api/ai/` | Classifier, anomaly checks, forecast and model metrics |

See [API payloads](docs/api_documentation.md) and the [test guide](docs/testing.md). Release verification covered 28 Django tests, five ML tests, a live Chrome flow, the Vite build and the Docker stack.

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
