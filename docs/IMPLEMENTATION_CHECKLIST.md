# FinSight AI — Implementation Checklist

Four-week B.Tech project plan. Complete one phase, verify it, then move on.

## Environment (verified)

| Tool | Version |
|------|---------|
| Python | 3.12.15 |
| Node.js | 22.23.3 |
| npm | 10.9.9 |
| Docker | 29.9.1 |
| Docker Compose | 5.6.0 |
| PostgreSQL (host) | 18.6 on port 5432 — **project DB uses Docker on 5433** |

---

## Phase 1 — Project setup and database

- [x] Repository structure (`frontend/`, `backend/`, `docs/`, `ml/`)
- [x] `.gitignore`, `.env.example`, `README.md`, `docker-compose.yml`
- [x] Python 3.12 virtualenv and `requirements.txt`
- [x] Django project `config` with apps: `accounts`, `transactions`, `analytics`, `budgets`, `ai_engine`
- [x] Custom `User` model (required before first migration)
- [x] Models: `Category`, `Transaction`, `Budget`, `PredictionHistory`, `MonthlyAnalytics`
- [x] PostgreSQL (Homebrew on 5432; Docker Compose on 5433 when Docker Desktop is running)
- [x] Initial migrations + default category seed
- [x] Django system checks
- [x] Vite + React + Tailwind scaffold
- [x] Development log updated

**Verify:** `docker compose up -d db` → `migrate` → `python manage.py check` → frontend `npm run build`

---

## Phase 2 — Django backend and authentication

- [x] DRF + SimpleJWT
- [x] `POST /api/auth/register/`
- [x] `POST /api/auth/login/`
- [x] `POST /api/auth/logout/`
- [x] `GET/PATCH /api/auth/profile/`
- [x] Password hashing (Django default PBKDF2/Argon2)
- [x] Authentication tests

**Verify:** register → login → access protected endpoint → logout

---

## Phase 3 — Transaction management

- [x] CRUD APIs for transactions (user-scoped)
- [x] Search/filter by date, category, type
- [x] CSV import with row-level validation
- [x] Admin registration
- [x] CRUD + permission + import tests

**Verify:** create/edit/delete/list/filter/import as authenticated user; other user’s records hidden

---

## Phase 4 — Dataset preparation

- [x] Synthetic labelled transaction generator
- [x] Optional public dataset notes
- [x] Preprocessing (clean text, TF-IDF pipeline)
- [x] Document synthetic vs real-world data

**Verify:** `python generate_data.py` produces train/test CSVs with fixed seed

---

## Phase 5 — Train and evaluate ML models

- [x] Random Forest Classifier (expense category)
- [x] Isolation Forest (unusual spending)
- [x] Random Forest Regressor (monthly forecast) + baseline
- [x] Chronological split for forecast (no leakage)
- [x] Save models with Joblib
- [x] Honest metrics (accuracy/precision/recall/F1, MAE/RMSE)

**Verify:** `evaluate_models.py` writes reports from actual test predictions

---

## Phase 6 — Integrate models with Django APIs

- [ ] Prediction service loads Joblib artifacts
- [ ] `POST /api/ai/classify/`
- [ ] `POST /api/ai/detect-anomalies/`
- [ ] `GET /api/ai/forecast/`
- [ ] `GET /api/ai/model-metrics/`
- [ ] User correction of classification
- [ ] Prediction history persistence
- [ ] Insufficient-data warnings
- [ ] ML API tests

**Verify:** classify a description, flag anomalies, forecast with warning if data is thin

---

## Phase 7 — React frontend

- [ ] Layout + sidebar
- [ ] Login, Register, Profile
- [ ] Dashboard, Transactions, Add Transaction
- [ ] AI Insights, Expense Prediction, Budgets
- [ ] Loading / empty / error states
- [ ] Form validation

**Verify:** pages render; production build succeeds

---

## Phase 8 — Connect frontend and backend

- [ ] Axios client + JWT interceptors
- [ ] Protected routes
- [ ] Wire all CRUD and AI pages
- [ ] CORS working with Vite

**Verify:** full login-to-dashboard flow against local API

---

## Phase 9 — Analytics, budgets, insights

- [ ] Summary / monthly / category / insights APIs
- [ ] Budget CRUD + utilisation + exceeded flags
- [ ] Recharts dashboard
- [ ] Insights derived only from DB + model outputs

**Verify:** dashboard numbers match transaction aggregates

---

## Phase 10 — Testing, documentation, deployment

- [ ] Backend test suite
- [ ] ML loading/prediction tests
- [ ] Frontend production build
- [ ] College docs (abstract through references)
- [ ] API / ML / architecture docs
- [ ] Docker full stack profile
- [ ] GitHub README

**Verify:** `manage.py test`, `npm run build`, `docker compose --profile full up --build`

---

## Out of scope (documented later if skipped)

- LSTM forecasting
- Bank account aggregation / screen scraping
- Paid LLM APIs for insights
- Multi-currency FX conversion
