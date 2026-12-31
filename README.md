# MOMATO · PostgreSQL edition

A React food ordering app with a FastAPI API, PostgreSQL 16, SQLAlchemy, Alembic and Nginx. Docker Compose runs the application locally. This edition starts with a new PostgreSQL volume. No connection to the earlier SQL Server database is configured. No customer, staff or order records have been copied.

## Windows quick start

1. Extract the ZIP into a **new folder**. Keep your original MOMATO project separate. Do not copy over the old .env.
2. Start Docker Desktop with Linux containers. Double-click **Start-MOMATO.cmd** inside the extracted MOMATO folder. The first run needs internet access for images and dependency installation. The launcher creates .env if absent, builds the stack, waits for health checks and seeds the empty local database.
3. Save the randomly generated admin and staff passwords displayed in the terminal on the first run. Open [MOMATO](http://127.0.0.1:8081/) and [Swagger](http://127.0.0.1:8081/api/docs). Create a customer account on the site.

If port 8081 is busy, change WEB_PORT in the new .env and rerun the launcher. Close the command window after saving your credentials. The containers continue running. From the MOMATO folder, run `docker compose stop` when finished and `docker compose start` to resume. The database is in the named pgdata volume. Keep the .env safe for restarts.

## Try the complete order flow

Use separate browser profiles for different roles. The kitchen account belongs to Crust & Co.

1. As a customer, choose a pizza there, open Bag, check out, save an address and place a cash order.
2. As staff, open Dashboard and progress through acceptance, preparation, ready for pickup, out for delivery and delivery.
3. Refresh the customer order. The admin dashboard shows the delivered sales and payment record. Online payments and refunds are simulated.

## Project layout

| Location | Purpose |
| --- | --- |
| frontend/src | React, React Router, shared API client and order UI |
| frontend/Dockerfile and nginx.conf | Build static assets, serve browser routes and forward /api/ |
| backend/routers | Accounts, menus, carts, orders and dashboard operations |
| backend/services.py | PostgreSQL row locking, totals and ownership queries |
| migrations/versions | Versioned schema and starting platform fees |
| compose.yaml | Database, one-time migration, API, Nginx and isolated test profile |
| tests | API tests and a browser scenario |

[Setup and troubleshooting](SETUP_GUIDE.md) · [Database](DATABASE_DOCUMENTATION.md) · [API](API_DOCUMENTATION.md) · [Test results](TESTING_GUIDE.md) · [Changes](PHASES.md)

The historical audit describes the original SQL Server upload. Use the current setup guide for this edition. Demo kitchens and dishes are fictional. Illustrative food photographs are from Unsplash, with photo IDs in the JPG filenames. Real payments, courier dispatch, reviews and GPS remain outside this local portfolio build.
