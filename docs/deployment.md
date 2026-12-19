# Deployment and verification

## Local Compose profile

Run [first setup](installation.md#2-prepare-python-configuration-and-models) before building. The raw data, local environment and models are excluded from image layers. The backend reads the trusted model directory through a read-only mount. The frontend embeds only the public synthetic comparison CSV. Rebuild after updating reports or dependencies. To refresh the chart, run `npm run sync-reports` from frontend before rebuilding.

| Service | Loopback address | Behavior |
|---|---|---|
| Nginx | http://127.0.0.1:8080 | Serves the SPA, supports deep links, forwards /api/ |
| Gunicorn | http://127.0.0.1:8001 | Runs migrations then starts Django with debug disabled |
| PostgreSQL 16 | 127.0.0.1:5433 | Stores data in the project postgres_data volume |

Override host ports with DOCKER_WEB_PORT, DOCKER_API_PORT and DOCKER_DB_PORT. POSTGRES_PORT controls the host Python client. The backend container always uses db:5432. Direct access to the admin static assets is outside the Nginx configuration.

```bash
docker compose --profile full config --quiet
docker compose --profile full up -d --build --wait
docker compose --profile full ps
curl -fsS http://127.0.0.1:8080/api/health/
docker compose --profile full exec -T backend python manage.py test
docker compose --profile full down
```

The first start initializes PostgreSQL credentials. Editing .env later does not rotate the existing role password. Use the same project name when restarting to reconnect to its volume. A project name such as `-p finsightverify` creates an independent stack and database. Do not remove volumes unless permanent data loss is intended.

## Before public hosting

The delivered HTTP profile binds to loopback. It is a local demonstration configuration. No external host, DNS, certificate or monitoring system has been provisioned.

1. Create separate credentials and a long random signing key in a secret store. Restrict Django hosts and browser origins. Keep debug off. Replace the local database role with a least-privileged runtime role and run migrations independently.
2. Configure a trusted TLS endpoint. Adapt the proxy and health probe to handle HTTPS before enabling DJANGO_HTTPS. The shipped Nginx config terminates HTTP only. For a TLS proxy, strip untrusted forwarding headers, set the scheme at the trusted boundary and configure Django accordingly. Test redirects, cookies and login on the final domain.
3. Set DJANGO_HSTS_SECONDS only after validating TLS. The deployment check with a temporary strong key, HTTPS and a positive HSTS duration reports W005 and W021. Subdomain coverage and preload remain disabled until domain ownership, HTTPS coverage and long-term commitments are confirmed. Never silence warnings just to pass a check.
4. Run `python manage.py check --deploy` with the actual deployment environment. Add request throttling, review token storage and XSS controls, and restrict logs. Session storage tokens are accessible to scripts running on the origin. Refresh revocation leaves an already issued access token valid until expiry.
5. Back up PostgreSQL securely and rehearse restoration into a separate database. Establish retention for prediction inputs and amounts. Deleting a transaction leaves prediction snapshots until removed separately or the account is deleted. Schedule `python manage.py flushexpiredtokens`.
6. Verify checksums, artifact provenance, package compatibility and test metrics. Restart workers after replacing models. Keep sensitive files outside the image and Git. Use the browser suite and monitor latency before increasing traffic.

## Troubleshooting

- A 503 on inference usually means missing artifacts. Train the five models and restart the backend.
- A failed source checksum requires reviewing the upstream change before accepting a new snapshot. Preserve a known-good cache.
- If the database is unhealthy check the host port, project name and volume credentials. Inspect `docker compose --profile full logs --tail 60 backend db` locally and redact sensitive values before sharing.
