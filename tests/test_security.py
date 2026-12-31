from datetime import datetime, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import insert

from backend import auth
from backend.database import engine
from backend.main import app
from backend.model import User
from backend.schemas import Staff, UserCreate
from backend.security import hash_password


@pytest.mark.parametrize("schema", [UserCreate, Staff])
def test_password_policy(schema):
    fields = dict(email="person@example.test", name="Person", phone="1234567891")
    if schema is Staff:
        fields["restaurant_id"] = 1
    for weak in ("short", " " * 18, "é" * 37):
        with pytest.raises(ValidationError):
            schema(password=weak, **fields)
    assert schema(password="phrase with spaces!", **fields)


@pytest.mark.parametrize("field", ["iat", "exp", "iss", "aud", "sub", "version"])
def test_token_requires_claims(field):
    now = int(datetime.now(timezone.utc).timestamp())
    claims = dict(iat=now, exp=now+60, iss=auth.ISSUER, aud=auth.AUDIENCE,
                  sub="person@example.test", version=0)
    del claims[field]
    token = jwt.encode(claims, auth.SECRET_KEY, algorithm=auth.ALGORITHM)
    assert auth.verify_access_token(token) is None


def test_existing_account_can_sign_in_and_revoke():
    email = "legacy@example.test"
    with engine.begin() as connection:
        connection.execute(insert(User).values(
            name="Legacy", email=email, phone="2000000888", role="customer",
            password=hash_password("legacy-pass")))
    client = TestClient(app, client=("legacy-test", 4567))
    response = client.post("/users/login", json={"email":email, "password":"legacy-pass"})
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    headers = {"Authorization": "Bearer " + response.json()["access_token"]}
    assert client.get("/users/me", headers=headers).status_code == 200
    assert client.post("/users/logout", headers=headers).status_code == 200
    assert client.get("/users/me", headers=headers).status_code == 401
    from sqlalchemy import delete
    with engine.begin() as connection:
        connection.execute(delete(User).where(User.email == email))


def test_throttle_and_cross_origin():
    client = TestClient(app, client=("rate-test", 1234), root_path="/api")
    headers = {"Origin": "https://outside.example", "Access-Control-Request-Method":"GET"}
    assert "access-control-allow-origin" not in client.options("/users/me", headers=headers).headers
    for _ in range(20):
        assert client.post("/users/login", json={}).status_code == 422
    limited = client.post("/users/login", json={})
    assert limited.status_code == 429
    assert limited.headers["retry-after"] == "60"
