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

Phase 9 computes dashboard values from PostgreSQL using Django ORM sums,
monthly groups and user-scoped prediction history. No snapshot refresh is
required. The React client cancels obsolete month requests. The workspace
still loads all paginated records for transaction search and editing, which
can slow startup for large accounts. The personal comparison chart and the
separate synthetic benchmark have distinct sources.

The [project report](../output/pdf/FinSight-AI.pdf) includes the architecture,
data flow, use cases and database diagrams on pages 3 and 4. The
[Compose profile](deployment.md) serves the production bundle on port 8080
and forwards API requests to Gunicorn on the internal network. PostgreSQL
persists in a named volume. Read-only local model files are mounted separately.
