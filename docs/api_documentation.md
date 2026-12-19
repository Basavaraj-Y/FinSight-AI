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

## Phase 6 prediction API

Use the same Bearer token as for transactions. Run the [ML setup](ml_documentation.md)
once per checkout. Restart Django after replacing cached models.

| Route | Request | Result |
|---|---|---|
| POST /api/ai/classify/ | `{"description":"metro ticket"}` | category, category_id and confidence between 0 and 1 |
| POST /api/ai/detect-anomalies/ | `{"transaction_id":42}` | status, score, reference median, explanation, source and warning |
| GET /api/ai/forecast/ | No body | next calendar month, predicted_expenses in INR, history_months and warning |
| GET /api/ai/model-metrics/ | No body | Offline evaluation report by algorithm and dataset |

Classification previews save a prediction without creating an expense.
To automatically assign a category on POST /api/transactions/, omit category
for an expense. A supplied category always wins. Income and CSV rows require
explicit categories. Unusable descriptions return 400. To correct an automatic
choice, PATCH /api/transactions/{id}/ with a different category ID. This sets
user_corrected_category and clears active AI attribution and confidence.
The original prediction remains in history. Corrections do not retrain the model.

Anomaly detection accepts only your own saved expenses. Other IDs return 404.
A positive score means unusual spending, which does not establish fraud.
Check source and warning before interpreting a public reference.

Forecast returns HTTP 200 with a null predicted_expenses and a warning for
insufficient history. A missing required model returns 503. Every successful
inference stores a user-scoped snapshot, including the input description or
financial values. Deleting an expense unlinks its history while retaining the
snapshot. Deleting the user removes their prediction history.

## Phase 8 budgets

All endpoints require a Bearer token. Use GET /api/budgets/ for paginated
monthly limits. POST /api/budgets/ accepts a JSON object such as

```json
{"year":2026,"month":12,"category":null,"amount":"25000.00"}
```

Use null for the overall limit or an expense category ID. Each account can
have one overall limit and one per expense category for a given month.
GET, PATCH, PUT and DELETE /api/budgets/{id}/ act only on the caller's limits.
Responses include category_name. Invalid amounts, income categories or duplicate
limits return 400.

## Phase 9 analytics

All four GET endpoints require a bearer token and use the authenticated
account. Pass `?month=2026-02` or omit it for the current India calendar
month. Invalid months and invalid timeline lengths return 400.

| Route | Response |
|---|---|
| /api/analytics/summary/ | Current and previous month totals, cumulative ledger balance, currency and up to five recent transactions |
| /api/analytics/monthly/ | Chronological series ending in the selected month. Use `months=1` through `36`, default 12 |
| /api/analytics/categories/ | Expense categories sorted by spending, their shares and budget utilization |
| /api/analytics/insights/ | Leading expense category, monthly spending change, count of checked expenses and saved unusual spending alerts |

Monthly balance is recorded income minus expenses. Savings rate divides that
balance by income and is null without income. Ledger balance accumulates
records through the end of the selected month, including any dated ahead
within that month. It does not include unrecorded opening balances. The
current month comparison uses recorded entries against the full previous
month. Missing activity gives zero recorded totals and a count of zero.

Budget remaining equals the limit minus applicable spending. Exceeded means
spending strictly above the limit, even by one paisa. Percentages are rounded
to two decimal places. Overall and category limits are independent.

Alerts use the latest saved anomaly check for each expense since its last
edit. Recheck edited expenses from AI Insights. The dashboard does not run
new model calls. The monthly predicted field uses the latest saved forecast
for the target month or null. The personal chart covers completed months
with actual entries and saved predictions. Missing forecasts stay blank.
