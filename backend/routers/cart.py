from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, insert, select, update

from ..database import engine
from ..dependencies import require_roles
from ..model import CartItem
from ..schemas import CartItemCreate, CartItemUpdate
from ..services import available, cart_id, quote

app = APIRouter()
customer = Depends(require_roles("customer"))


@app.get("/cart")
def cart(user=customer):
    with engine.begin() as c:
        return quote(c, cart_id(c, user))


@app.post("/cart/items", status_code=201)
def add(data: CartItemCreate, user=customer):
    with engine.begin() as c:
        key = cart_id(c, user)
        rid = available(c, data.food_id)
        if any(i["restaurant_id"] != rid for i in quote(c, key)["items"]):
            raise HTTPException(409, "Clear your cart before changing restaurants")
        line = c.execute(
            select(CartItem.id, CartItem.quantity).where(
                CartItem.cart_id == key, CartItem.food_id == data.food_id
            )
        ).first()
        if line:
            qty = line.quantity + data.quantity
            if qty > 99:
                raise HTTPException(400, "Maximum quantity is 99")
            c.execute(
                update(CartItem).where(CartItem.id == line.id).values(quantity=qty)
            )
        else:
            c.execute(insert(CartItem).values(cart_id=key, **data.model_dump()))
        return quote(c, key)


@app.put("/cart/items/{food_id}")
def edit(food_id: int, data: CartItemUpdate, user=customer):
    with engine.begin() as c:
        key = cart_id(c, user)
        available(c, food_id)
        if not c.execute(
            update(CartItem)
            .where(CartItem.cart_id == key, CartItem.food_id == food_id)
            .values(quantity=data.quantity)
        ).rowcount:
            raise HTTPException(404, "Missing item")
        return quote(c, key)


@app.delete("/cart")
@app.delete("/cart/items/{food_id}")
def remove(food_id: int | None = None, user=customer):
    with engine.begin() as c:
        key = cart_id(c, user)
        stmt = delete(CartItem).where(CartItem.cart_id == key)
        if food_id is not None:
            stmt = stmt.where(CartItem.food_id == food_id)
        c.execute(stmt)
        return quote(c, key)
