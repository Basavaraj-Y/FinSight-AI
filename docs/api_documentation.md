# API documentation

Base URL (local): `http://localhost:8000`

## Available in Phase 1

### GET `/api/health/`

Unauthenticated liveness check.

```json
{"status": "ok", "service": "finsight-ai"}
```

## Planned (later phases)

See `docs/IMPLEMENTATION_CHECKLIST.md` for the full route list:

- `/api/auth/*` — Phase 2
- `/api/transactions/*` — Phase 3
- `/api/ai/*` — Phase 6
- `/api/analytics/*` and `/api/budgets/*` — Phase 9
