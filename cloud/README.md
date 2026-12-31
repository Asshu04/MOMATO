# MOMATO portfolio deployment

Use a dedicated empty Neon Free PostgreSQL project in Singapore. Keep connection pooling off. Do not point this at a personal, local or production database. The cloud launcher applies Alembic migrations and adds demo kitchens and two role accounts on the first empty startup. Local Compose still uses Nginx and its own database.

1. Push the deployment files to the repository and confirm GitHub Actions succeeds.
2. In Render, choose a free Hobby workspace with no payment method. Create a Blueprint from the MOMATO main branch using render.yaml. Restrict repository access to MOMATO. Check that only one Free web service appears and the estimate is zero. Cancel if billing information, paid resources or access to unrelated repositories is requested.
3. Copy the direct PostgreSQL URI privately from Neon Connect into the Render NEON_DATABASE_URL secret field. Never put it in GitHub, chat or screenshots. The launcher requires certificate and hostname verification, with channel binding. Render generates a signing key and separate passwords for admin@demo.test and staff@demo.test. Keep these private. Changing the values after initial seeding does not reset existing passwords.
4. Once healthy, open the Render HTTPS URL and /api/health. Check that all five restaurants load. Use fictional account details, place a mock order and refresh it after delivery. Do not collect real customer data. Payment processing and dispatch are simulated.

The service serves the built React app and FastAPI on one port. The browser uses /api. The Render edge handles HTTPS. Free services may sleep, and the backend login limit can be shared by visitors behind the same proxy. Keep a separate database backup before schema changes. To stop hosting, suspend the web service without deleting the database.
