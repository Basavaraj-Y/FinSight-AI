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

## Phase 3 transactions

All routes below require `Authorization: Bearer <access>`. The server assigns
the signed-in user. A different user's transaction ID returns 404.

| Method and path | Result |
|---|---|
| GET /api/transactions/categories/ | Shared categories with id, name, kind and slug |
| GET /api/transactions/ | Newest first, 20 per page with count, next, previous and results |
| POST /api/transactions/ | 201 with the saved transaction |
| GET /api/transactions/{id}/ | One transaction |
| PUT /api/transactions/{id}/ | Update with all required fields |
| PATCH /api/transactions/{id}/ | Update selected fields |
| DELETE /api/transactions/{id}/ | 204 with no body |
| POST /api/transactions/import/ | Multipart upload using the file field |

Example JSON assuming Food has ID 1. Check the categories endpoint first.

```json
{
  "description": "Lunch",
  "amount": "180.50",
  "transaction_type": "expense",
  "category": 1,
  "transaction_date": "2026-01-02",
  "payment_method": "upi",
  "notes": "Canteen"
}
```

Use positive INR amounts with at most ten whole digits and two decimal places.
Category kind must match `income` or `expense`. Notes and payment method are optional.
Methods are `upi` (default), `card`, `cash`, `net_banking`, `wallet` and `other`.

Combine filters such as
`GET /api/transactions/?search=lunch&date_from=2026-01-01&date_to=2026-01-31&category=1&transaction_type=expense&page=1`.
Search matches description or notes ignoring case. Both dates are inclusive.

### CSV import

Use the [synthetic sample](transactions_sample.csv) as a template. CSV uses
category names or slugs instead of IDs. Use UTF-8, comma separators, unique
headers, at most 500 data rows and at most 1 MiB. Only notes and payment_method
may be omitted. From the project root with ACCESS set to your JWT access token,
the following command **adds three demonstration records**.

```bash
curl -H "Authorization: Bearer $ACCESS" -F "file=@docs/transactions_sample.csv" http://localhost:8000/api/transactions/import/
```

A successful request returns HTTP 200 with imported and rejected counts and
an errors array. Each error contains the ending line number (header is line 1)
and field messages. Valid rows are saved together. Retry only rejected rows
with the header because uploads are not deduplicated. Malformed files, invalid
headers, exceeded limits or no valid rows return HTTP 400 without saving anything.

## Planned (later phases)

See `docs/IMPLEMENTATION_CHECKLIST.md` for the full route list:

- `/api/ai/*` — Phase 6
- `/api/analytics/*` and `/api/budgets/*` — Phase 9
