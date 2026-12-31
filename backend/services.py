from decimal import ROUND_HALF_UP, Decimal

from fastapi import HTTPException
from sqlalchemy import func, insert, select

from .model import Cart, CartItem, Food, OrderItem, Payment, Restaurant, Settings, User


def cart_id(c, user):
    # Serialize cart writes and checkout against the same customer row.
    c.scalar(select(User.id).where(User.id == user["id"]).with_for_update())
    stmt = select(Cart.id).where(Cart.user_id == user["id"])
    key = c.scalar(stmt)
    return (
        key
        or c.execute(insert(Cart).values(user_id=user["id"])).inserted_primary_key[0]
    )


def quote(c, key):
    rows = c.execute(
        select(
            CartItem.food_id,
            Food.name.label("food_name"),
            Food.restaurant_id,
            Food.price,
            CartItem.quantity,
            Food.available,
            Restaurant.available.label("open"),
        )
        .select_from(CartItem)
        .join(Food)
        .join(Restaurant)
        .where(CartItem.cart_id == key)
    ).mappings()
    items = [dict(r, item_total=r.price * r.quantity) for r in rows]
    fee = c.execute(select(Settings.__table__).where(Settings.id == 1)).mappings().one()
    subtotal = sum((x["item_total"] for x in items), Decimal(0))
    delivery = fee.delivery if items else 0
    tax = (subtotal * fee.tax_percent / 100).quantize(
        Decimal(".01"), rounding=ROUND_HALF_UP
    )
    return dict(
        cart_id=key,
        items=items,
        subtotal=subtotal,
        delivery=delivery,
        tax=tax,
        total_amount=subtotal + delivery + tax,
    )


def available(c, id):
    row = c.execute(
        select(Food.restaurant_id, Food.available, Restaurant.available)
        .join(Restaurant)
        .where(Food.id == id)
    ).first()
    if not row:
        raise HTTPException(404, "Dish not found")
    if not all(row[1:]):
        raise HTTPException(409, "Dish or kitchen unavailable")
    return row[0]


def owned_orders(rid):
    # Match the entire order, including legacy rows.
    return (
        select(OrderItem.order_id)
        .join(Food)
        .group_by(OrderItem.order_id)
        .having(
            func.min(Food.restaurant_id) == rid, func.max(Food.restaurant_id) == rid
        )
    )


def details(c, row):
    items = c.execute(
        select(OrderItem.__table__).where(OrderItem.order_id == row.id)
    ).mappings()
    pay = (
        c.execute(select(Payment.__table__).where(Payment.order_id == row.id))
        .mappings()
        .first()
    )
    return dict(
        row,
        items=[dict(x, subtotal=x.unit_price * x.quantity) for x in items],
        payment=dict(pay) if pay else None,
    )
