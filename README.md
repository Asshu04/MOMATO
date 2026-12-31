# MOMATO

[![MOMATO integration](https://github.com/Asshu04/MOMATO/actions/workflows/momato.yml/badge.svg?branch=main)](https://github.com/Asshu04/MOMATO/actions/workflows/momato.yml)
![React 19](https://img.shields.io/badge/React-19-155e75)
![FastAPI](https://img.shields.io/badge/Python-FastAPI-087f72)
![PostgreSQL 16](https://img.shields.io/badge/PostgreSQL-16-32577c)
![Docker Compose](https://img.shields.io/badge/Docker-Compose-1853b5)

MOMATO is a food ordering app set in Bhubaneswar. Customers browse local kitchens and place orders. Restaurant staff manage the menu and move each order through delivery. Administrators track sales, payments and staff across restaurants.

[Run locally](#run-locally) · [Try an order](#try-an-order) · [Architecture](#architecture) · [Database](#database) · [API](#api) · [Tests](#tests)

![Customer storefront with restaurant search, category filters and saved kitchens](docs/screenshots/storefront.jpg)

## Try an order

Use separate browser profiles for each role. On a fresh install, the launcher prints the generated staff and admin passwords once.

| Role | Sign in | Walkthrough |
| --- | --- | --- |
| Customer | Register a new account | Choose **Crust & Co.**, add a pizza, save an address and place a cash on delivery order. |
| Restaurant staff | `staff@demo.test` | Open the dashboard, accept the order and advance it through preparation, pickup and delivery. |
| Administrator | `admin@demo.test` | Check the delivered sales total and the matching payment. Review users, restaurants and platform charges. |

| Restaurant • New order | Admin • After delivery |
| --- | --- |
| [![Restaurant dashboard showing an incoming order](docs/screenshots/staff.jpg)](docs/screenshots/staff.jpg) | [![Admin overview after a delivered order](docs/screenshots/admin.jpg)](docs/screenshots/admin.jpg) |

Refresh the customer order to see **delivered** and **COD · paid**. Mock online payments are marked paid at checkout. The demo simulates refunds and delivery updates. It does not process real payments or dispatch couriers.

## Run locally

Install Git and Docker Desktop with Linux containers on Windows. Start Docker Desktop, then run these commands in PowerShell for a fresh checkout.

```powershell
git clone https://github.com/Asshu04/MOMATO.git
Set-Location MOMATO
.\Start-MOMATO.cmd
```

The launcher generates local secrets if `.env` is missing, builds the images, applies migrations and seeds demo data. Save the generated credentials privately. New passwords require at least 15 characters and at most 72 UTF-8 bytes.

Open the [storefront](http://127.0.0.1:8081/) or [Swagger UI](http://127.0.0.1:8081/api/docs). If port 8081 is busy, change `WEB_PORT` in `.env` and rerun the launcher.

```powershell
docker compose ps
Invoke-RestMethod http://127.0.0.1:8081/api/health
docker compose exec backend python -m alembic current
```

Use `docker compose stop` and `docker compose start` for daily use. Keep your local `.env` and the `pgdata` volume. Running `docker compose down -v` deletes the database volume. This build uses PostgreSQL independently of the earlier SQL Server project.

## Architecture

```mermaid
flowchart LR
    B[Browser] -->|HTTP 8081| N[Nginx]
    N -->|Static files| R[React build]
    N -->|/api/| F[FastAPI]
    F -->|SQLAlchemy and psycopg| P[(PostgreSQL 16)]
    A[Alembic] -->|Migrations| P
```

Vite builds the React frontend with Tailwind CSS and shadcn/ui. Nginx serves the app, handles React Router deep links and forwards API calls to FastAPI. Compose waits for PostgreSQL and a successful migration before starting the backend.

[Checkout](backend/routers/orders.py) runs in a single database transaction. The API verifies address ownership, checks that the cart contains available dishes from one open kitchen and recalculates the total. If the customer supplied a different expected total, the API returns HTTP 409. A successful checkout saves the order, item prices and payment together and clears the cart.

## Database

```mermaid
erDiagram
    restaurants |o--o{ users : assigns
    restaurants ||--o{ foods : offers
    categories |o--o{ foods : groups
    users ||--o{ addresses : saves
    users ||--o| carts : owns
    carts ||--o{ cart_items : contains
    foods ||--o{ cart_items : references
    users ||--o{ orders : places
    orders ||--o{ order_items : includes
    foods ||--o{ order_items : references
    orders ||--o| payments : records
```

Order items preserve the dish name and unit price at checkout. Payments store the delivery address, tax and delivery charge. The standalone `platform_settings` table holds pricing settings. Alembic tracks schema revisions separately.

[SQLAlchemy models](backend/model.py) · [Migrations](migrations/versions) · [Database notes](DATABASE_DOCUMENTATION.md)

## API

The paths below use the Nginx prefix. Send the login token as `Authorization: Bearer <token>` for protected requests.

| Request | Access | Purpose |
| --- | --- | --- |
| `GET /api/restaurants` | Public | Browse kitchens |
| `POST /api/users/login` | Public | Sign in with email and password |
| `POST /api/cart/items` | Customer | Add a dish |
| `POST /api/orders` | Customer | Check out with an address and payment method |
| `PATCH /api/staff/orders/{id}/status` | Staff or admin | Advance an order |
| `GET /api/admin/payments` | Admin | Review the payment ledger |

[Full route list](API_DOCUMENTATION.md) · [OpenAPI schema](openapi.json) · [Authentication](backend/auth.py)

## Tests

Run the full integration check from the project root with Docker running and Python 3.12 available.

```powershell
.\Check-MOMATO.cmd
```

The [GitHub Actions workflow](.github/workflows/momato.yml) runs the same [verification script](ci/verify.py) on pushes and pull requests. It creates a disposable Compose project, runs pytest against a separate database, checks schema drift and exercises all three roles in Chromium. It then recreates the stack and verifies that the delivered order and matching payment survived.

For the API suite alone, run `docker compose --profile test run --build --rm tests`.

## Credits

Demo restaurants and menus are fictional. The JPG food photographs come from Unsplash, with photo IDs in the filenames. See the [shadcn/ui license](frontend/SHADCN-LICENSE.md).
