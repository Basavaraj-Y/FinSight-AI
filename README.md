# FinSight AI

Intelligent personal finance analytics and predictive intelligence system.

B.Tech final-year project: React + Django REST + PostgreSQL + scikit-learn.

## Current status

**Phase 9 complete.** React now uses Django for authentication, profiles, transactions, CSV import, budget limits and ML predictions. Django computes monthly totals, budget usage and spending insights for the dashboard. Personal forecast comparisons use saved predictions. See [API documentation](docs/api_documentation.md) and [docs/IMPLEMENTATION_CHECKLIST.md](docs/IMPLEMENTATION_CHECKLIST.md).

## Stack

| Layer | Technology |
|-------|------------|
| Frontend | React, Vite, Tailwind CSS, Recharts, Axios, React Router |
| Backend | Python 3.12, Django, Django REST Framework |
| Database | PostgreSQL 16 (Docker, port 5433) |
| ML | scikit-learn, Pandas, NumPy, Joblib |

## Quick start

Requires Python 3.12, Node 22+, and PostgreSQL.

**Database:** this machine already had Homebrew PostgreSQL on port 5432, so Phase 1 used a local `finsight` database. If you prefer Docker, start Docker Desktop and set `POSTGRES_PORT=5433`, then `docker compose up -d db`.

```bash
# Only for a new checkout. Preserve existing local settings.
if [ ! -f .env ]; then
  cp .env.example .env
  python3.12 -c 'import secrets, pathlib; p = pathlib.Path(".env"); p.write_text(p.read_text().replace("DJANGO_SECRET_KEY=", "DJANGO_SECRET_KEY=" + secrets.token_urlsafe(48)))'
fi
# Optional: docker compose up -d db

python3.12 -m venv backend/.venv
source backend/.venv/bin/activate
pip install -r backend/requirements.txt
cd backend
python manage.py migrate
python manage.py check
# First checkout only, with network access. Model files stay local.
cd ml
python generate_data.py
python train_classifier.py
python train_anomaly.py
python train_forecast.py
python evaluate_models.py
cd ..
python manage.py test
python manage.py runserver
```

Health check: [http://localhost:8000/api/health/](http://localhost:8000/api/health/)

Start React from the project root in a second terminal, then open [FinSight](http://127.0.0.1:5173) and create an account. Entries persist in PostgreSQL.

```bash
cd frontend
npm install
npm run dev
```

## Project layout

```
backend/     Django API, ORM models, ML training scripts
frontend/    React SPA
docs/        Architecture, database, API, ML, tests, log
```

## Currency

All amounts are Indian Rupees (₹). They are stored as decimals, not floating-point.

## Security notes

- Copy `.env.example` to `.env`. Never commit `.env`.
- Do not store bank login credentials in this app.
- User financial rows are scoped by `user_id` (enforced in APIs from Phase 2 onward).
