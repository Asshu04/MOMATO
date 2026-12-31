"""Short-lived, versioned access tokens for the MOMATO API."""
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY or len(SECRET_KEY.strip()) < 32:
    raise RuntimeError("SECRET_KEY is missing or too short. Configure at least 32 characters.")

ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
if not 1 <= ACCESS_TOKEN_EXPIRE_MINUTES <= 120:
    raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be between 1 and 120.")

ISSUER = "momato"
AUDIENCE = "momato-api"
ALGORITHM = "HS256"


def create_access_token(data: dict):
    now = datetime.now(timezone.utc)
    claims = {
        "sub": data["sub"],
        "version": data["version"],
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)


def verify_access_token(token: str):
    try:
        claims = jwt.decode(
            token, SECRET_KEY, algorithms=[ALGORITHM],
            issuer=ISSUER, audience=AUDIENCE,
            options={"require": ["sub", "version", "iss", "aud", "iat", "exp"]},
        )
        if not claims["sub"] or type(claims["version"]) is not int:
            return None
        return claims["sub"], claims["version"]
    except (jwt.InvalidTokenError, TypeError, ValueError, OverflowError):
        return None
