"""Same-origin portfolio deployment. The local Compose stack remains independent."""
import os
from pathlib import Path

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.applications import Starlette
from starlette.exceptions import HTTPException
from starlette.routing import Mount
from starlette.staticfiles import StaticFiles


class Storefront(StaticFiles):
    async def get_response(self, path, scope):
        try:
            return await super().get_response(path, scope)
        except HTTPException as exc:
            if exc.status_code != 404 or path.startswith("assets/") or Path(path).suffix:
                raise
            return await super().get_response("index.html", scope)


def create_app():
    from backend.main import app as api

    site = Starlette(routes=[
        Mount("/api", app=api),
        Mount("/", app=Storefront(directory="frontend/dist", html=True)),
    ])

    async def headers(request, call_next):
        response = await call_next(request)
        policy = "frame-ancestors 'none'; object-src 'none'; base-uri 'self'"
        if not request.url.path.startswith(("/api/docs", "/api/redoc")):
            policy += ("; default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline';"
                       " img-src 'self' data:; form-action 'self'")
        response.headers["Content-Security-Policy"] = policy
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        return response

    site.add_middleware(BaseHTTPMiddleware, dispatch=headers)
    return site


def configure():
    from sqlalchemy.engine import make_url

    url = make_url(os.environ.pop("NEON_DATABASE_URL"))
    if (url.drivername != "postgresql" or not url.host or not url.host.endswith(".neon.tech")
            or "-pooler." in url.host or not url.database or not url.username or not url.password):
        raise RuntimeError("Use a direct Neon PostgreSQL connection string with pooling off.")
    os.environ.update(POSTGRES_DB=url.database, POSTGRES_HOST=url.host,
                      POSTGRES_PORT=str(url.port or 5432), POSTGRES_USER=url.username,
                      POSTGRES_PASSWORD=url.password, PGSSLMODE="verify-full",
                      PGSSLROOTCERT="/etc/ssl/certs/ca-certificates.crt",
                      PGCHANNELBINDING="require")


def prepare():
    from alembic import command
    from alembic.config import Config
    from backend.demo import main as seed

    passwords = [os.environ.pop(k) for k in ("ADMIN_PASSWORD", "STAFF_PASSWORD")]
    if (len(set(passwords + [os.environ["SECRET_KEY"]])) != 3
            or any(len(p.strip()) < 20 or len(p.encode()) > 72 for p in passwords)):
        raise RuntimeError("Provide distinct random demo passwords of 20 to 72 ASCII characters.")
    command.upgrade(Config("alembic.ini"), "head")
    seed(passwords=passwords)


if __name__ == "__main__":
    import uvicorn

    configure()
    app = create_app()
    prepare()
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "10000")),
                access_log=False, proxy_headers=False)
