from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Unicode,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

try:
    from .database import Base
except ImportError:  # Supports direct script execution
    from database import Base


# --------------------------------
# RESTAURANT
# --------------------------------


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    location = Column(String(150), nullable=False)
    phone = Column(String(20), nullable=False)

    available = Column(Boolean, nullable=False, server_default="1")
    foods = relationship(
        "Food",
        back_populates="restaurant",
    )


# --------------------------------
# USER
# --------------------------------


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    active = Column(Boolean, nullable=False, server_default="1")
    version = Column(Integer, nullable=False, server_default="0")
    password = Column(String(255), nullable=False)

    # Defines the user's permission level
    role = Column(
        String(20),
        nullable=False,
        default="customer",
        server_default="customer",
    )

    # Connects restaurant staff to their assigned restaurant
    restaurant_id = Column(
        Integer,
        ForeignKey("restaurants.id"),
        nullable=True,
    )

    cart = relationship(
        "Cart",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    orders = relationship(
        "Order",
        back_populates="user",
        cascade="all, delete-orphan",
    )


# --------------------------------
# FOOD
# --------------------------------


class Food(Base):
    __tablename__ = "foods"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(255), nullable=True)
    available = Column(Boolean, nullable=False, server_default="1")
    category_id = Column(Integer, ForeignKey("categories.id"), index=True)
    price = Column(Numeric(12, 2), CheckConstraint("price>0"), nullable=False)

    restaurant_id = Column(
        Integer,
        ForeignKey("restaurants.id"),
        nullable=False,
    )

    restaurant = relationship(
        "Restaurant",
        back_populates="foods",
    )

    cart_items = relationship(
        "CartItem",
        back_populates="food",
    )

    # Historical order items reference their original food record.
    order_items = relationship(
        "OrderItem",
        back_populates="food",
    )


# --------------------------------
# CART
# --------------------------------


class Cart(Base):
    __tablename__ = "carts"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="cart",
    )

    items = relationship(
        "CartItem",
        back_populates="cart",
        cascade="all, delete-orphan",
    )

    __table_args__ = ()


# --------------------------------
# CART ITEM
# --------------------------------


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)

    cart_id = Column(
        Integer,
        ForeignKey("carts.id"),
        nullable=False,
    )

    food_id = Column(
        Integer,
        ForeignKey("foods.id"),
        nullable=False,
    )

    quantity = Column(
        Integer,
        nullable=False,
        default=1,
    )

    cart = relationship(
        "Cart",
        back_populates="items",
    )

    food = relationship(
        "Food",
        back_populates="cart_items",
    )

    __table_args__ = (
        UniqueConstraint(
            "cart_id",
            "food_id",
            name="uq_cart_food",
        ),
        CheckConstraint(
            "quantity > 0",
            name="ck_cart_item_quantity_positive",
        ),
    )


# --------------------------------
# ORDER
# --------------------------------


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    status = Column(
        String(30),
        nullable=False,
        default="placed",
    )

    total_amount = Column(
        Numeric(10, 2),
        nullable=False,
        default=0,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    user = relationship(
        "User",
        back_populates="orders",
    )

    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        CheckConstraint(
            "total_amount >= 0",
            name="ck_order_total_nonnegative",
        ),
    )


# --------------------------------
# ORDER ITEM
# --------------------------------


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False,
        index=True,
    )

    food_id = Column(
        Integer,
        ForeignKey("foods.id"),
        nullable=False,
    )

    # Preserve the food name at the time of purchase.
    food_name = Column(
        String(100),
        nullable=False,
    )

    quantity = Column(
        Integer,
        nullable=False,
    )

    # Preserve the food price at the time of purchase.
    unit_price = Column(
        Numeric(10, 2),
        nullable=False,
    )

    order = relationship(
        "Order",
        back_populates="items",
    )

    food = relationship(
        "Food",
        back_populates="order_items",
    )

    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="ck_order_item_quantity_positive",
        ),
        CheckConstraint(
            "unit_price >= 0",
            name="ck_order_item_price_nonnegative",
        ),
    )


class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True)
    name = Column(Unicode(60), unique=True, nullable=False)


class Address(Base):
    __tablename__ = "addresses"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    address = Column(Unicode(350), nullable=False)


class Payment(Base):
    __tablename__ = "payments"
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, unique=True)
    reference = Column(String(40), unique=True, nullable=False)
    method = Column(
        String(10), CheckConstraint("method IN ('cod','mock')"), nullable=False
    )
    status = Column(
        String(15),
        CheckConstraint("status IN ('paid','pending','void','refunded')"),
        nullable=False,
    )
    amount = Column(Numeric(10, 2), CheckConstraint("amount>=0"), nullable=False)
    delivery = Column(Numeric(10, 2), nullable=False)
    tax = Column(Numeric(10, 2), nullable=False)
    destination = Column(Unicode(350), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class Settings(Base):
    __tablename__ = "platform_settings"
    id = Column(Integer, primary_key=True, autoincrement=False)
    delivery = Column(Numeric(8, 2), nullable=False)
    tax_percent = Column(Numeric(5, 2), nullable=False)
