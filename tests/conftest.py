"""Use a fresh PostgreSQL schema per pytest run, with no public fallback."""

import os
import secrets
from pathlib import Path
import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from alembic import command
from alembic.config import Config

root = Path(__file__).resolve().parents[1]
load_dotenv(root / ".env")
schema = "test_" + secrets.token_hex(12)
os.environ.update(
    PGOPTIONS="-c search_path=" + schema, SECRET_KEY=secrets.token_hex(32)
)


@pytest.fixture(scope="session", autouse=True)
def schema_setup():
    from backend.database import DATABASE_URL, engine

    if os.getenv("MOMATO_TEST") != "1":
        pytest.fail(
            "Use the isolated compose test service or explicitly set MOMATO_TEST=1 on a disposable PostgreSQL instance."
        )
    control = create_engine(DATABASE_URL)
    with control.begin() as c:
        c.exec_driver_sql(f'CREATE SCHEMA "{schema}"')
    try:
        with engine.connect() as c:
            assert c.exec_driver_sql("select current_schema()").scalar() == schema
        config = Config(str(root / "alembic.ini"))
        command.upgrade(config, "head")
        command.upgrade(config, "head")
        command.check(config)
        yield
    finally:
        engine.dispose()
        with control.begin() as c:
            c.exec_driver_sql(f'DROP SCHEMA "{schema}" CASCADE')
        control.dispose()
