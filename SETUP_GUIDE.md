# Setup and troubleshooting

## Compose

Use a recent Docker Desktop with Compose v2, Linux containers and enough free disk for the build. Local Python, Node and PostgreSQL installations are unnecessary for the Docker path. On Windows, Start-MOMATO.cmd performs the demo setup automatically.

For a manual launch from the extracted project root, create .env from .env.example. Fill POSTGRES_PASSWORD and SECRET_KEY with different random values generated locally. Use at least 32 random bytes each encoded as hex. Do not reuse an existing .env. In a shell with Python available, this command creates the file only if it does not already exist.

```sh
python -c "from pathlib import Path; import secrets; s=Path('.env.example').read_text().replace('POSTGRES_PASSWORD=', 'POSTGRES_PASSWORD='+secrets.token_hex(32)).replace('SECRET_KEY=', 'SECRET_KEY='+secrets.token_hex(32)); open('.env','x').write(s)"
docker compose config --quiet
docker compose up --build -d --wait --wait-timeout 180
docker compose ps -a
```

The migrate container should finish with exit code 0. db, backend and nginx should become healthy. The database is internal. Compose explicitly selects db on port 5432. Only the Nginx port is published on loopback.

Choose one initialization path on an empty database.

- For sample menus and two random local logins, run `docker compose exec -T backend python -m backend.demo`. Save the printed credentials privately. Rerunning skips existing data.
- For a blank installation, run `docker compose exec backend python -m backend.bootstrap_admin`. It prompts for the initial admin. Create restaurants, categories, staff and dishes from the admin dashboard. Avoid the demo launcher if you want to keep a new installation blank.

## Common checks

- Open http://127.0.0.1:8081/api/health and expect {"status":"ok"}. Inspect startup failures with `docker compose logs --tail 80 db migrate backend nginx`.
- For a port conflict, change WEB_PORT in .env and run the up command again. Nginx forwards /api/ to FastAPI. The application and API use the same browser origin.
- If PostgreSQL authentication fails on an existing volume, restore the original .env credentials. Changing the password variable after initial creation does not update the existing database role.
- If a demo password is lost, setup will not reprint it. Use a separate Compose project name with a fresh volume for an independent demo. Save credentials and stop the first stack before reusing its port.
- To restart after removing containers, run the up command again. Keep the database volume. Removing volumes destroys the data.

## Development outside Docker

Use an independent empty PostgreSQL database owned by a development account and configure the POSTGRES_* fields in .env. Python 3.12 and Node 22.12+ are suitable. Install requirements.txt in a virtual environment. From the root run `python -m alembic upgrade head`, optionally `python -m backend.demo`, then `python -m uvicorn backend.main:app`. In frontend run `npm ci` and `npm run dev`. The Vite proxy targets port 8000. This path uses the developer database, separate from Compose.

## Before public deployment

The current setup targets local use. Use HTTPS, separate migration and restricted runtime roles, managed secrets, backups and restore tests. Review browser token storage, proxy trust, shared rate limiting, dependency updates, pagination, logging and load behavior. Do not deploy sample accounts publicly. The initial Compose PostgreSQL user has database administration privileges.
