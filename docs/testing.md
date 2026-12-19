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

## Phase 7

With Node 22 and Google Chrome installed, from the repository root run

```bash
cd frontend
npm ci
npm run build
npm test
npm run dev
```

The browser suite launches an isolated Vite server and headless Chrome. It checks
nine routes at 1366px and 375px, registration validation, transaction creation,
editing and deletion, recalculated totals, and a budget overrun. Open the Vite
URL for manual review. Use sample details only. Reload to restore the preview.
The two evaluation snapshots can be refreshed after training with
`npm run sync-reports` from frontend on macOS or Linux.
