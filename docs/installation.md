# Installing FinSight AI

These instructions use a macOS or Linux shell. On Windows, run the Linux commands in WSL with a compatible Docker Desktop setup. Choose one launch method after the shared setup.

## 1. Required installations

| Install | Docker stack | Local development | Verification |
|---|---|---|---|
| Git | Required for cloning | Required for cloning | `git --version` |
| Python 3.12 with pip and venv | Required on host for training | Required | `python3.12 --version` |
| Docker Engine with Compose v2 or newer | Required | Optional database service | `docker info` and `docker compose version` |
| Node.js 22 and npm | Supplied by image | Required | `node -v` and `npm -v` |
| PostgreSQL | Version 16 in Compose | Local server or Compose database | `pg_isready` |
| Google Chrome | Optional | Required for browser tests only | Launch Chrome |
| ReportLab | Optional | Only for regenerating the PDF | See section 5 |

Download installers from [Git](https://git-scm.com/downloads), [Python](https://www.python.org/downloads/), [Docker](https://www.docker.com/products/docker-desktop/), [Node.js](https://nodejs.org/en/download), [PostgreSQL](https://www.postgresql.org/download/) and [Chrome](https://www.google.com/chrome/). On Linux ensure the Python installation includes the venv module. No GPU or paid API key is required.

Clone with an account that has repository access. Alternatively, extract the GitHub source ZIP and open its top-level folder.

```bash
git clone https://github.com/Basavaraj-Y/FinSight-AI.git
cd FinSight-AI
```

The [root Python requirements](../requirements.txt) include the [backend dependencies](../backend/requirements.txt). The React app uses [package.json](../frontend/package.json) and [package-lock.json](../frontend/package-lock.json). Use npm ci to install the locked versions.

## 2. Prepare Python, configuration and models

Run these commands from a checkout on macOS or Linux with Python 3.12. Model artifacts are local. Both startup options use the same preparation step. The first run needs internet access for packages and two public CSV sources.

```bash
python3.12 -m venv backend/.venv
source backend/.venv/bin/activate
python -m pip install -r requirements.txt
python - <<'PY'
from pathlib import Path
import secrets
config = Path(".env")
if not config.exists():
    template = Path(".env.example").read_text()
    config.write_text(template.replace("DJANGO_SECRET_KEY=", "DJANGO_SECRET_KEY=" + secrets.token_urlsafe(48))
                              .replace("POSTGRES_PASSWORD=finsight", "POSTGRES_PASSWORD=" + secrets.token_urlsafe(30)))
    config.chmod(0o600)
PY
cd backend/ml
python generate_data.py
python train_classifier.py
python train_anomaly.py
python train_forecast.py
python evaluate_models.py
python -m unittest test_pipeline
cd ../..
```

Existing environment files are preserved. Set a unique signing key and matching database credentials. Keep the environment file, datasets and trained artifacts private. Load only trusted Joblib files.

## 3A. Run with Docker Compose

With Compose available, start the three services from the repository root.

```bash
docker compose --profile full up -d --build --wait
docker compose --profile full ps
curl -fsS http://127.0.0.1:8080/api/health/
```

Open [FinSight](http://127.0.0.1:8080). Nginx serves the compiled SPA and forwards API calls to Gunicorn. Django migrates PostgreSQL automatically. The database uses a named volume on port 5433. Stop the stack while preserving that volume with `docker compose --profile full down`.

## 3B. Run with local development servers

Use Node 22 and PostgreSQL. Set POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER and POSTGRES_PASSWORD in .env to match an existing database. For a Docker-only database use `docker compose up -d db` and set POSTGRES_PORT to 5433. The database role needs permission to create a temporary database for tests.

```bash
source backend/.venv/bin/activate
cd backend
python manage.py migrate
python manage.py check
python manage.py runserver
```

In a second terminal from the project root run

```bash
cd frontend
npm ci
npm run dev
```

Open [React](http://127.0.0.1:5173) and check [Django](http://127.0.0.1:8000/api/health/). Set VITE_API_BASE_URL in the root .env for a different API origin. Only variables prefixed VITE_ belong in the browser.

## 4. Verify the installation

Open the app and register a new account. Import [the sample CSV](transactions_sample.csv) once, then select January 2026. The three rows should show ₹45,000 income and ₹220.50 expenses. The local demonstration account and its credentials are not shipped with the repository.

For automated checks run the appropriate block from the root. Django creates and destroys a separate test database. Run the suites sequentially.

**Docker**

```bash
docker compose --profile full exec -T backend python manage.py test
```

**Local development**

```bash
source backend/.venv/bin/activate
cd backend
python manage.py test
cd ../frontend
npm run build
npm test
```

Chrome must be installed for the last command. Leave port 5197 available for the test runner. More details are in [testing](testing.md).

## 5. Optional report tools

The [PDF](../output/pdf/FinSight-AI.pdf) is included. To rebuild it from the repository root with the Python environment active run

```bash
python -m pip install -r docs/requirements.txt
python docs/build_report.py
```

## Troubleshooting

- **Repository not found** — Confirm GitHub access to the private repository and check your Git account.
- **Database connection refused** — Confirm the server is running and check the host port and credentials in .env. Native PostgreSQL usually uses 5432. Compose exposes 5433 by default.
- **Missing model or HTTP 503** — Complete all training steps and restart Django. The five Joblib files must exist in backend/ml/saved_models before starting the containers.
- **Source checksum mismatch** — Review the upstream dataset version and the [ML documentation](ml_documentation.md). Do not disable the integrity checks.
- **Different frontend port** — Update CORS_ORIGINS in .env to include the actual browser origin, then restart Django and Vite.
- **Port conflict or HTTPS setup** — See the [deployment guide](deployment.md).
