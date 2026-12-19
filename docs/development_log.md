# Development log

## 2026-12-19 — Phase 1: Project setup and database

**What was done**

- Inspected the empty Git workspace.
- Confirmed Python 3.12, Node 22, Docker Compose, and a host PostgreSQL already bound to port 5432.
- Chose Docker PostgreSQL on **host port 5433** to avoid clashing with the existing local server.
- Created repository layout: `backend/`, `frontend/`, `docs/`, `backend/ml/`.
- Added Django 5 project `config` with apps `accounts`, `transactions`, `analytics`, `budgets`, `ai_engine`.
- Defined models: custom `User`, `Category`, `Transaction`, `Budget`, `PredictionHistory`, `MonthlyAnalytics`.
- Seeded default INR-oriented income/expense categories via a data migration.
- Scaffolded Vite + React + Tailwind.
- Added Docker Compose, `.env.example`, and Phase 1 tests.

**How to verify**

```bash
docker compose up -d db
cd backend && source .venv/bin/activate
python manage.py migrate
python manage.py check
python manage.py test
cd ../frontend && npm run build
```

**Verification (2026-12-19)**

- `python manage.py migrate` — applied, including category seed (15 rows).
- `python manage.py check` — 0 issues.
- `python manage.py test` — 5 tests OK.
- `npm run build` — Vite production build succeeded.
- Docker Desktop was **not running** on this machine. Local Homebrew PostgreSQL 18 on port **5432** was used (`finsight` / `finsight`). `docker-compose.yml` remains ready (host port 5433) for when Docker is available.

**Status:** Phase 1 complete. Waiting to start Phase 2 (authentication).

## Phase 2 — Django authentication

Added registration, email login, token refresh, protected profile access and logout.
Django hashes passwords through create_user. SimpleJWT checks the access token
and identifies request.user, so the profile endpoint needs no client-supplied user ID.
The blacklist tables record revoked refresh tokens. The signing key now comes from
the environment without a hardcoded fallback.

Applied PostgreSQL migrations. Django checks passed with no pending model changes.
All nine tests passed, including four new authentication tests. The Vite build passed.
See [testing instructions](testing.md#phase-2). Phase 3 covers transaction management.

## Phase 3 — Transaction management

Reused the existing models, admin registrations and seeded categories. The API
restricts every lookup to the authenticated user's transactions. A shared serializer
checks manual entries and CSV rows, including matching category and transaction type.
CSV imports report rejected rows and save valid entries in one database transaction.
See the [API guide](api_documentation.md#phase-3-transactions) and
[test commands](testing.md#phase-3).

PostgreSQL migration checks passed without schema changes. All 16 backend tests
passed, including seven new API tests. Dataset preparation is next.

## Phase 4 — Data preparation

Added checksum-verified public INR expenses and US consumption data, a seeded
synthetic ledger and preprocessing. Running generate_data.py produced 4,549
training and 1,245 test examples. See [sources and commands](ml_documentation.md).

## Phase 5 — Offline training and evaluation

Trained and reloaded a Random Forest text classifier, two Isolation Forests
and two monthly Random Forest regressors. Saved held-out reports and baseline
comparisons. Fixed a classifier deserialization issue by cleaning text before
vectorization. Verified loading from backend/ and passed five ML tests and
16 Django tests. The public classifier scored 30/43. Real household forecasting
remains unverified. See [results and limits](ml_documentation.md).
Phase 6 will connect predictions to Django.

## Phase 6 — Django ML integration

Connected four authenticated endpoints to the local models and offline reports.
Added automatic expense classification, manual corrections, user-specific
anomaly and forecast fitting, insufficient-history warnings and prediction
snapshots. Reused the existing tables. Migration checks, all 23 Django tests
and five ML tests passed. See [API examples](api_documentation.md#phase-6-prediction-api)
and [verification commands](testing.md#phase-6). Next is Phase 7 React UI.

## Phase 7 — React frontend preview

Implemented all nine routes, responsive navigation, Recharts cash flow and
category views, transaction editing and filtering, local budget tracking,
profile and authentication forms. The dashboard derives values from a fictional
INR ledger. AI pages use copies of the Phase 5 evaluation reports. Personal
predictions, JWT authentication and database writes await API integration.
Preview state resets on reload. Added locally hosted Manrope, Lucide icons
and Playwright Core for browser tests using installed Chrome.

The production build and [browser suite](testing.md#phase-7) passed at desktop
and mobile widths. Phase 8 connects the frontend to Django.

## Phase 8 — Live Django integration

Replaced sample data with protected React routes and Axios calls to Django.
Added token renewal, server logout, profile updates, paginated ledger loading,
transaction editing, CSV import reports and live classification, anomaly checks,
forecasting and metrics. Brought basic budget CRUD forward so limits persist.
Dashboard calculations still run in React. The synthetic comparison remains
labelled and separate from personal predictions.

Verified 24 Django tests, the production build, and a Chrome integration test
using a temporary database. Verified the running Vite origin can read Django's
401 response for a protected endpoint without a token. No schema changes.
See [browser test instructions](testing.md#phase-8-browser-integration).

## Phase 9 — Analytics, budget utilization and insights

Added four authenticated analytics endpoints backed by live aggregates.
Connected the dashboard, budget bars and personal forecast history to these
responses. Monthly insights show spending changes, leading categories,
overruns and previously checked unusual expenses. Kept synthetic benchmark
results separate. No database schema changes.

All 28 Django tests, the production build and the Chrome integration suite
passed. Verified all four local analytics routes return 401 without credentials.
See [analytics API](api_documentation.md#phase-9-analytics) and
[verification commands](testing.md#phase-9-analytics). Phase 10 remains.

## Phase 10 — Verification and submission materials

Fixed creation of the ignored dataset cache on a fresh checkout and verified
both downloads. Pinned the core ML versions, added container exclusions,
automatic migrations, loopback ports, Gunicorn and a compiled React bundle
served by Nginx. Verified the full stack under the isolated finsightverify
Compose project and stopped it without deleting the volume.

The 28 Django tests passed both locally and in Docker. The five ML tests,
Vite build and live browser suite passed. Captured six screenshots using
fictional test data and generated a ten-page project report. Reviewed all
rendered pages. Updated the README, checklist and [release checks](testing.md).

The release targets local demonstration. Hosting and domain-specific HTTPS
settings remain deployment decisions. The [deployment guide](deployment.md)
describes the two HSTS warnings and the remaining operational safeguards.
