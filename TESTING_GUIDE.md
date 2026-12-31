# Verification report · 29 December 2026

| Check | Result |
| --- | --- |
| Fresh Python 3.12 environment | Dependencies installed and pip check passed |
| PostgreSQL 16.2 with psycopg | Real isolated database, password authentication and UTF-8 |
| Alembic | Upgrade, schema comparison, downgrade and re-upgrade passed on disposable data. Repeat upgrade passed. |
| Automated tests | 20 passed. One Starlette TestClient deprecation warning about httpx in the clean environment. |
| React | npm ci and Vite production build passed. Vite ignored React Router module directives during bundling. |
| Nginx 1.26.3 | Configuration, static app, deep-link fallback, /api/health, Swagger and OpenAPI passed |
| Chromium | Customer registration at mobile width, login, menu, bag, address, COD checkout, staff login and all delivery transitions, admin visibility, customer refresh and order reload passed |
| Database readback | Joined order and payment rows showed delivered, cod and paid after the browser run |
| Docker Compose 2.26.1 | Configuration parsed including the test profile. No Docker daemon was available to run image builds or containers. |
| Windows | The launcher has not been run on Windows. |

The integration run used native processes. Nginx used local paths, port 8081 and the loopback API upstream in place of Docker DNS. The frontend used its production build. Isolated checks do not verify Docker networking, image installation or persistence across Docker Desktop restarts.

## Run the backend suite in Docker

From the project root with the new .env present, run

```sh
docker compose --profile test run --build --rm tests
docker compose --profile test stop test-db
```

The test database uses temporary storage and a separate hostname. Pytest also creates a random PostgreSQL schema, applies Alembic twice, checks for model drift and removes only that schema. Tests cover configuration, validation, authentication, roles, address ownership, restaurant isolation, profiles, categories, menu availability, pricing, dashboard permissions, session revocation, checkout races, payment rollback, status transitions, refunds and throttling. A concurrency test requires exactly one successful order and one empty-cart rejection.

## Repeat the browser flow

Only use a disposable seeded local demo. This creates a real test customer and order. Run the application first and use a separate terminal with Python and Playwright installed. In PowerShell set STAFF_PASSWORD and ADMIN_PASSWORD to the generated demo passwords for the current session. Set MOMATO_WEB if you changed the port.

```powershell
python -m pip install playwright
python -m playwright install chromium
$env:STAFF_PASSWORD = Read-Host "Demo staff password"
$env:ADMIN_PASSWORD = Read-Host "Demo admin password"
python tests/browser_flow.py
```

After the run, stop and restart the stack and check that the order remains in the admin dashboard. This verifies the named volume on your machine. The browser scenario covers the main workflow, not every form or production load.
