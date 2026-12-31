from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import IntegrityError

from ..auth import create_access_token
from ..database import engine
from ..dependencies import (
    get_authenticated_user,
    get_current_user,
    get_current_user_email,
    get_user_by_email,
    require_roles,
)
from ..model import Address, Cart, User
from ..schemas import (
    Destination,
    Profile,
    UserCreate,
    UserLogin,
)
from ..security import hash_password, verify_password

app = APIRouter()


@app.post("/users/register", status_code=201)
def register_user(user: UserCreate):
    hashed_password = hash_password(user.password)

    try:
        with engine.begin() as connection:
            existing_email = connection.execute(
                select(User.id).where(User.email == user.email)
            ).first()

            if existing_email:
                raise HTTPException(
                    status_code=409,
                    detail="Email already registered",
                )

            existing_phone = connection.execute(
                select(User.id).where(User.phone == user.phone)
            ).first()

            if existing_phone:
                raise HTTPException(
                    status_code=409,
                    detail="Phone number already registered",
                )

            result = connection.execute(
                insert(User).values(
                    name=user.name,
                    email=user.email,
                    phone=user.phone,
                    password=hashed_password,
                    role="customer",
                )
            )

            primary_key = result.inserted_primary_key

            if primary_key is None:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to retrieve the created user ID",
                )

            user_id = primary_key[0]

            connection.execute(insert(Cart).values(user_id=user_id))

            created_user = (
                connection.execute(
                    select(
                        User.id,
                        User.name,
                        User.email,
                        User.phone,
                        User.role,
                    ).where(User.id == user_id)
                )
                .mappings()
                .first()
            )

            if created_user is None:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to retrieve the created user",
                )

            return dict(created_user)

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Email or phone number already exists",
        )


# =========================================================
# USER LOGIN
# =========================================================


@app.post("/users/login")
def login_user(user: UserLogin):
    with engine.connect() as connection:
        existing_user = get_user_by_email(
            connection,
            user.email,
        )

        if existing_user is None or not existing_user["active"]:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password",
            )

        if not verify_password(
            user.password,
            existing_user["password"],
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password",
            )

        access_token = create_access_token(
            data={"version": existing_user["version"], "sub": existing_user["email"]}
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
        }


# =========================================================
# CURRENT USER PROFILE
# =========================================================


@app.get("/users/me")
def get_my_profile(
    email: str = Depends(get_current_user_email),
):
    with engine.connect() as connection:
        user = get_current_user(connection, email)

        return {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "phone": user["phone"],
            "role": user["role"],
            "restaurant_id": user["restaurant_id"],
        }


# =========================================================
# ACCOUNT AND ADDRESS MANAGEMENT
# =========================================================


customer = Depends(require_roles("customer"))


@app.post("/users/logout")
def logout(user=Depends(get_authenticated_user)):
    with engine.begin() as c:
        c.execute(
            update(User).where(User.id == user["id"]).values(version=User.version + 1)
        )
    return {"message": "All sessions closed"}


@app.put("/users/me")
def profile(data: Profile, user=Depends(get_authenticated_user)):
    with engine.begin() as c:
        c.execute(update(User).where(User.id == user["id"]).values(**data.model_dump()))
    return data


@app.get("/addresses")
def addresses(user=customer):
    with engine.connect() as c:
        return (
            c.execute(select(Address.__table__).where(Address.user_id == user["id"]))
            .mappings()
            .all()
        )


@app.post("/addresses", status_code=201)
def save(data: Destination, user=customer):
    with engine.begin() as c:
        return {
            "id": c.execute(
                insert(Address).values(user_id=user["id"], address=data.address)
            ).inserted_primary_key[0]
        }


def change_address(id, user, stmt):
    with engine.begin() as c:
        if (
            c.execute(
                stmt.where(Address.id == id, Address.user_id == user["id"])
            ).rowcount
            == 0
        ):
            raise HTTPException(404, "Address not found")
    return {"id": id}


@app.put("/addresses/{id}")
def edit_address(id: int, data: Destination, user=customer):
    return change_address(id, user, update(Address).values(address=data.address))


@app.delete("/addresses/{id}")
def remove_address(id: int, user=customer):
    return change_address(id, user, delete(Address))
