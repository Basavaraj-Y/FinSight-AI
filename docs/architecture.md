# System architecture

FinSight AI is a three-tier web application:

1. **React (Vite)** — dashboard UI, charts, forms.
2. **Django REST Framework** — JSON APIs, authentication, validation.
3. **PostgreSQL** — durable store for users, transactions, budgets, and prediction history.
4. **Scikit-learn models** — trained offline, saved with Joblib, loaded by `ai_engine` at request time.

```
Browser  -->  React (port 5173)
                |
                |  JSON + JWT
                v
           Django API (port 8000)
                |
        +-------+--------+
        v                v
   PostgreSQL        Joblib models
   (Docker :5433)    (backend/ml/saved_models)
```

Phase 1 delivered the project skeleton, database schema, and health endpoint.
Phase 2 added email login and JWT authentication. Phase 3 added user-scoped transaction APIs and CSV imports. Phases 4 and 5 added offline data preparation and model training. Phase 6 connects authenticated Django views to the ML service and prediction history. Phase 7 provides a nine-screen React preview with in-memory data. Phase 8 replaces the preview with an Axios client and authenticated Django APIs.

The browser keeps JWTs in sessionStorage for the current tab. Concurrent 401
responses share one refresh request. Each request retries at most once. An
invalid refresh token sends the user back to sign-in. Signing out clears local
state even if server revocation fails. The sign-in page reports that failure.

React currently fetches all transaction and budget pages and computes the
dashboard and filters locally. This can slow down large accounts. Phase 9
covers server-side aggregates. The synthetic benchmark line chart remains
a static evaluation snapshot, separate from the user's live forecast.
