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
