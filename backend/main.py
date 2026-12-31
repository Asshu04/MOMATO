import os
import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from .routers import cart, catalog, management, orders, users

app = FastAPI(title="MOMATO API")
# The browser and API share an origin through Nginx or Vite.
origins = [x.strip() for x in os.getenv("FRONTEND_ORIGINS", "").split(",") if x.strip()]
if "*" in origins:
    raise RuntimeError("Configure explicit frontend origins")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "PUT"],
    allow_headers=["Authorization", "Content-Type"],
)
attempts = defaultdict(deque)
lock = Lock()


@app.middleware("http")
async def limit(request: Request, call_next):
    if request.method == "POST" and request.scope["path"].removeprefix(
        request.scope.get("root_path", "")
    ).rstrip("/") in (
        "/users/login",
        "/users/register",
    ):
        with lock:
            now = time.monotonic()
            for key in list(attempts):
                if attempts[key][-1] < now - 60:
                    del attempts[key]
            q = attempts[request.client.host if request.client else "local"]
            while q and q[0] < now - 60:
                q.popleft()
            if len(q) >= 20:
                return JSONResponse(
                    {"detail": "Too many attempts. Wait one minute."}, 429,
                    headers={"Retry-After": "60", "Cache-Control": "no-store"},
                )
            q.append(now)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    e = exc.errors()[0]
    return JSONResponse(
        {"detail": ".".join(map(str, e["loc"][1:])) + " — " + e["msg"]}, 422
    )


@app.exception_handler(IntegrityError)
async def conflict(request, exc):
    return JSONResponse(
        {
            "detail": "Duplicate or linked record. Check references or disable this item."
        },
        409,
    )


@app.get("/")
def home():
    return {"message": "Welcome to MOMATO API"}


for module in (users, catalog, cart, management, orders):
    app.include_router(module.app)


@app.get("/health")
def health():
    from sqlalchemy import select
    from .database import engine
    from .model import Settings

    with engine.connect() as c:
        if c.scalar(select(Settings.id).where(Settings.id == 1)) != 1:
            return JSONResponse({"status": "unready"}, 503)
    return {"status": "ok"}
