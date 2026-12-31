from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select

from .auth import verify_access_token
from .database import engine
from .model import User

security = HTTPBearer()


def get_current_user_email(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    token = credentials.credentials.strip()

    if token.lower().startswith("bearer "):
        token = token[7:].strip()

    email = verify_access_token(token)

    if email is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    subject, version = email
    with engine.connect() as c:
        u = get_current_user(c, subject)
        if not u["active"] or version != u["version"]:
            raise HTTPException(401, "Session expired")
    return subject


def get_user_by_email(connection, email):
    return (
        connection.execute(select(User.__table__).where(User.email == email))
        .mappings()
        .first()
    )


def get_current_user(connection, email):
    user = get_user_by_email(connection, email)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found",
        )

    return user


def get_authenticated_user(
    email: str = Depends(get_current_user_email),
):
    with engine.connect() as connection:
        user = get_current_user(connection, email)
        return dict(user)


# =========================================================
# ROLE-BASED AUTHORIZATION
# =========================================================


def require_roles(*allowed_roles):

    def role_checker(
        current_user: dict = Depends(get_authenticated_user),
    ):
        if current_user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to perform this action",
            )

        return current_user

    return role_checker


def get_current_customer_email(
    current_user: dict = Depends(require_roles("customer")),
):
    return current_user["email"]


def ensure_restaurant_access(
    current_user: dict,
    restaurant_id: int,
):
    """
    Admin can access every restaurant.
    Restaurant staff can access only their assigned restaurant.
    """

    if current_user["role"] == "admin":
        return

    if current_user["role"] == "restaurant_staff":
        assigned_restaurant_id = current_user["restaurant_id"]

        if assigned_restaurant_id == restaurant_id:
            return

    raise HTTPException(
        status_code=403,
        detail="You do not have permission to manage this restaurant",
    )
