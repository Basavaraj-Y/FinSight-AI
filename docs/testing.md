# Testing

## Phase 1

From `backend/` with the virtualenv active and PostgreSQL running:

```bash
python manage.py check
python manage.py test
```

Tests covered:

- Custom user creation and password hashing
- Seeded categories
- Transaction type/category mismatch rejected
- Health endpoint

Frontend: `npm run build` in `frontend/`.

## Phase 2

From the repository root with PostgreSQL running and .env configured, run

```bash
cd backend
source .venv/bin/activate
python manage.py migrate
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test accounts.test_auth -v 2
python manage.py test
```

The session test registers a user, signs in, reads the protected profile,
refreshes access, logs out and verifies that refresh now fails with HTTP 401.
The remaining API tests exercise validation, unauthenticated access and isolation
between users. Django creates and removes a separate PostgreSQL test database.

## Phase 3

With PostgreSQL running, from the project root run

```bash
cd backend
source .venv/bin/activate
python manage.py migrate --check
python manage.py check
python manage.py test transactions -v 2
python manage.py test
```

Tests cover CRUD, filtering, authentication, cross-account isolation, validation
during partial edits, mixed CSV results and files that must leave no records.

## Phases 4 and 5

Run the [generation, training and evaluation commands](ml_documentation.md)
before running the five ML tests from backend/ml. These check seeded data,
disjoint descriptions, saved model predictions, chronological anomaly splits,
lag features and handling of insufficient or missing monthly data.

## Phase 6

Generate local models first using the [training instructions](ml_documentation.md).
From the project root with PostgreSQL running:

```bash
source backend/.venv/bin/activate
cd backend
python manage.py migrate --check
python manage.py test ai_engine -v 2
python manage.py test
cd ml
python -m unittest test_pipeline
```

The integration tests exercise real inference, permissions, manual overrides,
history, fallback alerts, missing artifacts and forecast eligibility.

## Phase 8 browser integration

Install backend dependencies and generate the ML artifacts as described in
the README. Have PostgreSQL available, with permission to create a test
database. Install Google Chrome and Node 22. Run from the project root on macOS
or Linux with the Python virtual environment at backend/.venv.

```bash
cd frontend
npm ci
npm run build
npm test
```

The suite runs Django LiveServerTestCase with an isolated test database, a
temporary Django port and Vite on 127.0.0.1:5197. Leave that port available.
Do not run another Django test suite against the same test database concurrently.

Chrome exercises protected navigation, registration validation, profile edits,
token renewal, automatic classification and correction, CSV row errors and
pagination, transaction CRUD, persistent budget changes, all prediction routes,
desktop and mobile layouts, logout and sign-in. The tests generate their own
records. To update the synthetic benchmark chart after retraining, run
`npm run sync-reports` from frontend.

## Phase 9 analytics

From the project root run the following commands sequentially with PostgreSQL
running and local models prepared.

```bash
cd backend
source .venv/bin/activate
python manage.py test analytics -v 2
python manage.py test
cd ../frontend
npm run build
npm test
```

Analytics tests cover leap day, year boundaries, missing data, account
isolation, one-paisa overruns and stale or repeated predictions. Chrome
checks chart data labels, monthly totals, budget alerts, saved checks and
switching to an empty month and back.

## Phase 10 release verification · 19 December 2026

| Check | Observation |
|---|---|
| Django check, migrate --check and migration drift | Passed |
| Django tests | 28 passed locally and the same 28 in Compose |
| ML test_pipeline | Five passed |
| Fresh source cache | Verified both digests, 4,549 train and 1,245 test rows |
| Browser test | Passed with an isolated PostgreSQL database and Chrome |
| Production bundle | Vite build passed |
| Container checks | Full profile built, migrations applied, Nginx deep link and API health succeeded |
| Dependencies | pip check passed and npm audit --omit=dev reported zero vulnerabilities |
| Deployment check | HTTPS simulation with a temporary signing key retained W005 and W021. See [deployment](deployment.md). |

To regenerate the six screenshots, run `FINSIGHT_SCREENSHOTS=1 npm test` in
frontend. This seeds 243 fictional records in the temporary test database.
The current month and model output can change. Verify captions and totals
before rebuilding the report. The PDF generator needs ReportLab, a documentation
dependency only. From the repository root in a separate Python environment run

```bash
python -m pip install reportlab==4.4.9
python docs/build_report.py
```

The [report](../output/pdf/FinSight-AI.pdf) uses the saved screenshots and
evaluation results. Pages 3 and 4 contain the architecture, data flow, use cases
and entity relationships. No institutional cover sheet or signatures are included.
