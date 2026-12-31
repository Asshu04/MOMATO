from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, func, insert, select, update

from ..database import engine
from ..dependencies import require_roles
from ..model import Category, Order, Payment, Restaurant, Settings, User
from ..schemas import Account, Fees, Label, Staff
from ..security import hash_password
from ..services import owned_orders

app = APIRouter()
admin = Depends(require_roles("admin"))
team = Depends(require_roles("admin", "restaurant_staff"))


@app.get("/staff/dashboard")
def stats(user=team):
    with engine.connect() as c:
        scope = select(Order.id, Order.status, Order.total_amount)
        if user["role"] != "admin":
            scope = scope.where(Order.id.in_(owned_orders(user["restaurant_id"])))
        orders = scope.subquery()
        result = dict(
            orders=c.scalar(select(func.count()).select_from(orders)),
            revenue=c.scalar(
                select(func.sum(orders.c.total_amount)).where(
                    orders.c.status == "delivered"
                )
            )
            or 0,
        )
        if user["role"] == "admin":
            result.update(
                customers=c.scalar(
                    select(func.count(User.id)).where(User.role == "customer")
                ),
                restaurants=c.scalar(select(func.count(Restaurant.id))),
            )
        return result


@app.get("/admin/users")
def users(user=admin):
    with engine.connect() as c:
        return (
            c.execute(
                select(
                    User.id,
                    User.name,
                    User.email,
                    User.phone,
                    User.role,
                    User.active,
                    User.restaurant_id,
                )
            )
            .mappings()
            .all()
        )


@app.post("/admin/staff", status_code=201)
def staff(data: Staff, user=admin):
    values = data.model_dump()
    values["password"] = hash_password(data.password)
    with engine.begin() as c:
        return {
            "id": c.execute(
                insert(User).values(role="restaurant_staff", **values)
            ).inserted_primary_key[0]
        }


@app.patch("/admin/users/{id}")
def account(id: int, data: Account, user=admin):
    with engine.begin() as c:
        role = c.scalar(select(User.role).where(User.id == id))
        if not role:
            raise HTTPException(404, "Account not found")
        if role == "admin" or (data.restaurant_id and role != "restaurant_staff"):
            raise HTTPException(403, "Invalid account change")
        if not data.model_fields_set:
            raise HTTPException(400, "Specify account changes")
        c.execute(
            update(User)
            .where(User.id == id)
            .values(version=User.version + 1, **data.model_dump(exclude_unset=True))
        )
    return {"id": id}


@app.get("/categories")
def categories():
    with engine.connect() as c:
        return c.execute(select(Category.__table__)).mappings().all()


@app.post("/categories", status_code=201)
def create(data: Label, user=admin):
    with engine.begin() as c:
        return {
            "id": c.execute(
                insert(Category).values(name=data.name)
            ).inserted_primary_key[0]
        }


@app.put("/categories/{id}")
def rename(id: int, data: Label, user=admin):
    with engine.begin() as c:
        if not c.execute(
            update(Category).where(Category.id == id).values(name=data.name)
        ).rowcount:
            raise HTTPException(404, "Missing category")
    return data


@app.delete("/categories/{id}")
def remove(id: int, user=admin):
    with engine.begin() as c:
        c.execute(delete(Category).where(Category.id == id))
    return {"id": id}


@app.get("/admin/settings")
def settings(user=admin):
    with engine.connect() as c:
        return (
            c.execute(select(Settings.__table__).where(Settings.id == 1))
            .mappings()
            .one()
        )


@app.put("/admin/settings")
def configure(data: Fees, user=admin):
    with engine.begin() as c:
        c.execute(update(Settings).where(Settings.id == 1).values(**data.model_dump()))
    return data


@app.get("/admin/payments")
def payments(user=admin):
    with engine.connect() as c:
        return (
            c.execute(select(Payment.__table__).order_by(Payment.id.desc()))
            .mappings()
            .all()
        )
