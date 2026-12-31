# Phase 3.1 · Continuous integration

Extract the contents into the existing MOMATO FINAL root, beside compose.yaml. This update adds Check-MOMATO.cmd, ci/ and .github/workflows/momato.yml. It uses the existing Phase 2 code and tests. It does not overwrite the app or set up cloud deployment.

## Run locally

Start Docker Desktop in Linux container mode. Use Python 3.12 with the Windows launcher and internet access. Double-click Check-MOMATO.cmd or run it from PowerShell.

```powershell
.\Check-MOMATO.cmd
```

A Python virtual environment and Playwright are installed temporarily. Chromium is cached on the host. The first run can take several minutes and uses extra disk space. Stop if any check fails and review the first error, including the step number.

## What runs

1. Validate the Compose model with a random project name and an empty environment file. Use fresh credentials and a free loopback port.
2. Prepare Chromium for the browser scenario.
3. Build the API tests and run them against test-db.
4. Build the Phase 2 frontend and start PostgreSQL, migrations, FastAPI and Nginx. Check for schema drift, API health, OpenAPI and React deep links.
5. Seed fictional data and use the existing browser test for registration, checkout, kitchen delivery and admin visibility.
6. Recreate the disposable containers with the same volume and check the delivered order and matching paid COD transaction. Then remove the temporary project's containers and volumes.

The success line begins with PASS. A failure or cancellation may leave temporary Docker resources if cleanup cannot run. Identify the exact momato-check- project in the first line and inspect it in Docker Desktop. Never remove the volume of your working momato-pg stack.

## GitHub

The workflow runs the same Python entry point on a hosted Linux runner after you add the files to your repository and enable Actions. It runs for pushes, pull requests and manual dispatch. It uses read-only repository access and generates temporary credentials. Keep .env, old frontend backups, local databases and private files outside Git. Inspect the staged files before pushing. Do not publish internship code without permission.
