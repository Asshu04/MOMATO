from decimal import Decimal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, insert, select, update

from ..database import engine
from ..dependencies import get_authenticated_user, require_roles
from ..model import Address, CartItem, Order, OrderItem, Payment
from ..schemas import Checkout, OrderStatusUpdate
from ..services import cart_id, details, owned_orders, quote

app = APIRouter()
customer = Depends(require_roles("customer"))
team = Depends(require_roles("admin", "restaurant_staff"))
transitions = {
    "placed": {"accepted", "rejected", "cancelled"},
    "accepted": {"preparing", "cancelled"},
    "preparing": {"ready_for_pickup"},
    "ready_for_pickup": {"out_for_delivery"},
    "out_for_delivery": {"delivered"},
}
aliases = {"confirmed": "accepted", "ready": "ready_for_pickup"}


@app.post("/orders", status_code=201)
def checkout(data: Checkout, user=customer):
    with engine.begin() as c:
        key = cart_id(c, user)
        destination = c.scalar(
            select(Address.address).where(
                Address.id == data.address_id, Address.user_id == user["id"]
            )
        )
        if not destination:
            raise HTTPException(404, "Choose your delivery address")
        bill = quote(c, key)
        items = bill["items"]
        if not items:
            raise HTTPException(400, "Your cart is empty")
        if len({i["restaurant_id"] for i in items}) != 1 or any(
            not i["available"]
            or not i["open"]
            or not 1 <= i["quantity"] <= 99
            or i["price"] <= 0
            for i in items
        ):
            raise HTTPException(409, "Review unavailable or invalid cart items")
        total = bill["total_amount"]
        if total > Decimal("99999999.99") or (
            data.expected_total is not None and total != data.expected_total
        ):
            raise HTTPException(409, "Review your updated cart total")
        oid = c.execute(
            insert(Order).values(
                user_id=user["id"], status="placed", total_amount=total
            )
        ).inserted_primary_key[0]
        for i in items:
            c.execute(
                insert(OrderItem).values(
                    order_id=oid,
                    food_id=i["food_id"],
                    food_name=i["food_name"],
                    quantity=i["quantity"],
                    unit_price=i["price"],
                )
            )
        c.execute(
            insert(Payment).values(
                order_id=oid,
                method=data.method,
                status="paid" if data.method == "mock" else "pending",
                reference=uuid4().hex,
                amount=total,
                delivery=bill["delivery"],
                tax=bill["tax"],
                destination=destination,
            )
        )
        c.execute(delete(CartItem).where(CartItem.cart_id == key))
        return details(
            c,
            c.execute(select(Order.__table__).where(Order.id == oid)).mappings().one(),
        )


def scoped(user):
    stmt = select(Order.__table__)
    if user["role"] == "admin":
        return stmt
    if user["role"] == "restaurant_staff" and user["restaurant_id"]:
        return stmt.where(Order.id.in_(owned_orders(user["restaurant_id"])))
    if user["role"] == "customer":
        return stmt.where(Order.user_id == user["id"])
    raise HTTPException(403, "No assigned restaurant")


def one(c, user, id):
    row = c.execute(scoped(user).where(Order.id == id)).mappings().first()
    if not row:
        raise HTTPException(404, "Order not found")
    return row


def history(user):
    with engine.connect() as c:
        return [
            details(c, x)
            for x in c.execute(scoped(user).order_by(Order.id.desc())).mappings().all()
        ]


@app.get("/orders")
def mine(user=customer):
    return history(user)


@app.get("/staff/orders")
def kitchen(user=team):
    return history(user)


@app.get("/orders/{id}")
def order(id: int, user=Depends(get_authenticated_user)):
    with engine.connect() as c:
        return details(c, one(c, user, id))


def transition(id, user, target):
    with engine.begin() as c:
        row = one(c, user, id)
        old = aliases.get(row.status, row.status)
        new = aliases.get(target, target)
        if new not in transitions.get(old, set()):
            raise HTTPException(409, "Order cannot move from " + old + " to " + new)
        result = c.execute(
            update(Order)
            .where(Order.id == id, Order.status == row.status)
            .values(status=new)
        )
        if result.rowcount == 0:
            raise HTTPException(409, "Order changed. Refresh.")
        if new in ("rejected", "cancelled", "delivered"):
            pay = update(Payment).where(Payment.order_id == id)
            if new != "delivered":
                c.execute(pay.where(Payment.status == "paid").values(status="refunded"))
            c.execute(
                pay.where(Payment.status == "pending").values(
                    status="paid" if new == "delivered" else "void"
                )
            )
        return details(c, one(c, user, id))


@app.post("/orders/{id}/cancel")
def cancel(id: int, user=customer):
    return transition(id, user, "cancelled")


@app.patch("/staff/orders/{id}/status")
def move(id: int, data: OrderStatusUpdate, user=team):
    return transition(id, user, data.status)
