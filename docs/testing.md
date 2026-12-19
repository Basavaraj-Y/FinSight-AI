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
