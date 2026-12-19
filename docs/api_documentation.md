# API documentation

Base URL (local): `http://localhost:8000`

## Available in Phase 1

### GET `/api/health/`

Unauthenticated liveness check.

```json
{"status": "ok", "service": "finsight-ai"}
```

## Phase 2 authentication

Send JSON under `/api/auth/`. Protected requests require `Authorization: Bearer <access>`.

| Method and path | JSON fields | Success |
|---|---|---|
| POST register/ | email, password, optional full_name and phone | 201 profile |
| POST login/ | email, password | 200 access and refresh tokens |
| POST refresh/ | refresh | 200 new access token |
| GET profile/ | Protected, no body | 200 current profile |
| PATCH profile/ | Protected, full_name and/or phone | 200 updated profile |
| POST logout/ | Protected, refresh belonging to caller | 204 empty |

Profile responses include id, email, full_name, phone and currency (INR).
Registration lowercases email and uses Django password validators. Phone can be blank
or 7–15 digits with an optional leading + (15 characters maximum).
Invalid form data returns 400. Bad credentials or an invalid access token return 401.

SimpleJWT defaults give access tokens five minutes and refresh tokens one day.
Logout blocks reuse of the supplied refresh token. Clear both tokens on the client
because existing access tokens remain valid until expiry. Other sessions stay active.
Use a private random DJANGO_SECRET_KEY in .env and HTTPS in deployment.
Run `python manage.py flushexpiredtokens` periodically to prune expired entries.

## Planned (later phases)

See `docs/IMPLEMENTATION_CHECKLIST.md` for the full route list:

- `/api/transactions/*` — Phase 3
- `/api/ai/*` — Phase 6
- `/api/analytics/*` and `/api/budgets/*` — Phase 9
