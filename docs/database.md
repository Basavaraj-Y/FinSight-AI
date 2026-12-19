# Database schema (Phase 1)

PostgreSQL database `finsight`. Django ORM owns all tables. Currency is INR; amounts are `Numeric(12,2)`.

## Tables

### users (`accounts.User`)

Custom user (extends Django `AbstractUser`). Login field: `email`.

| Column | Notes |
|--------|--------|
| id | PK |
| email | unique, used as `USERNAME_FIELD` |
| username | still required by Django admin |
| password | hashed |
| full_name, phone | optional profile |
| currency | default `INR` |

### categories

Shared lookup. Seeded with 9 expense + 6 income system rows.

Unique on `(slug, kind)`.

### transactions

| Column | Notes |
|--------|--------|
| user_id | FK, CASCADE |
| description, amount, transaction_type | type is `income` or `expense` |
| category_id | FK, PROTECT (cannot delete a used category) |
| transaction_date, payment_method | |
| is_ai_classified, ai_confidence, user_corrected_category | filled in Phase 6 |
| created_at, updated_at | |

Validation: category `kind` must match `transaction_type`. Amount ≥ 0.01.

Indexes: `(user, transaction_date)`, `(user, transaction_type)`, `(user, category)`.

### budgets

One **overall** budget per user/month (`category` NULL) and one row per expense category.

Partial unique constraints enforce this in PostgreSQL.

### prediction_history

JSON snapshots of each ML call (classification / anomaly / forecast).

### monthly_analytics

Optional cache of monthly income/expense totals.

## Isolation

Every financial table has `user_id`. APIs in later phases filter by `request.user`.
