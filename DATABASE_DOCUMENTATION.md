# Database guide

| Tables | Purpose and integrity |
| --- | --- |
| users, restaurants | Unique user email and phone. Staff are linked by restaurant_id. Active state and token version control access. Restaurant closure retains history. |
| categories, foods | Optional category, restaurant foreign key, decimal rupee price and availability. Linked dishes should be disabled when deletion conflicts. |
| carts, cart_items | One bag per customer, one row per dish. Quantities are capped at 99 by the API. PostgreSQL cart mutations lock the customer row with SELECT FOR UPDATE. This serializes competing checkouts and also protects creation of a missing bag. |
| addresses | Customer-owned delivery text. Changes never edit previous destinations. |
| orders, order_items | Timestamp, status and totals, with immutable dish names and unit prices. Staff ownership derives from all referenced dishes. Food reassignment is disabled. |
| payments | One record per new order with unique reference, destination snapshot, amount, fee, tax and method. No card information. Legacy orders can have no payment. |
| platform_settings | Single configuration row. Initial delivery fee is ₹30 per nonempty bag and tax is 0%. The admin can change both. Tax is calculated on food subtotal and rounded half up to paise. |

## PostgreSQL and Alembic

Revision 0001 creates the 11 application tables, foreign keys, unique constraints, checks, indexes and default settings row. Alembic stores its own revision in alembic_version. The migration contains a frozen schema and does not depend on runtime table creation. Each Compose startup runs upgrade head before the API starts. Check the current revision and compare the schema against the ORM with these commands.

```sh
docker compose exec backend python -m alembic current
docker compose exec backend python -m alembic check
```

For future changes, generate and review revisions in a developer checkout against a disposable database. Keep the generated script under migrations/versions and rebuild the containers. Never rely on schema changes written only inside a running container. Downgrading 0001 drops application tables. Only exercise that path on disposable data.

## Data boundary

This is a schema and application migration. SQL Server connection handling, pyodbc and the file-based demo database have been removed. No SQL Server queries, exports, changes or imports are part of startup or tests. Existing accounts and historical orders remain at the original source. Any future transfer should use a separately authorized export, a staging database, preserved IDs and relationships, sequence alignment and checks of counts and monetary totals before cutover.

## Backup

For the default local project, run these from the root before a schema change. Use a unique backup filename and store it privately outside the project.

```sh
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc -f /tmp/momato.dump'
docker compose cp db:/tmp/momato.dump ../momato-backup.dump
```

Test restoration into a separate database before trusting the backup. Never commit a database dump.
