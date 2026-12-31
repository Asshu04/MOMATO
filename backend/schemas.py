from decimal import Decimal
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]
Phone = Annotated[
    str, StringConstraints(strip_whitespace=True, pattern=r"^\+?[0-9]{7,15}$")
]
Price = Annotated[Decimal, Field(gt=0, le=999999, decimal_places=2)]
Location = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=150)
]
Id = Annotated[int, Field(gt=0)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def nonnull(self):
        for k in self.model_fields_set:
            if getattr(self, k) is None and k not in ("description", "category_id"):
                raise ValueError(f"{k} is required")
        return self


class Profile(Input):
    name: Name
    phone: Phone


class RestaurantCreate(Profile):
    location: Location


class RestaurantUpdate(Input):
    name: Name | None = None
    phone: Phone | None = None
    location: Location | None = None
    available: bool | None = None


class UserLogin(Input):
    email: str = Field(min_length=1, max_length=150)
    password: str = Field(min_length=1, max_length=72)

    @field_validator("email")
    @classmethod
    def normalize(cls, v):
        return v.strip().lower()

    @field_validator("password")
    @classmethod
    def size(cls, v):
        if len(v.encode()) > 72:
            raise ValueError("Maximum 72 UTF-8 bytes")
        return v


class UserCreate(Profile, UserLogin):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=150)
    password: str = Field(min_length=15, max_length=72)

    @field_validator("password")
    @classmethod
    def new_password(cls, value):
        if not value.strip():
            raise ValueError("Password cannot be blank")
        return value


class Staff(UserCreate):
    restaurant_id: Id


class FoodCreate(Input):
    name: Name
    description: str | None = Field(None, max_length=255)
    price: Price
    restaurant_id: Id
    category_id: Id | None = None


class FoodUpdate(Input):
    name: Name | None = None
    description: str | None = Field(None, max_length=255)
    price: Price | None = None
    available: bool | None = None
    category_id: Id | None = None


class CartItemUpdate(Input):
    quantity: int = Field(gt=0, le=99)


class CartItemCreate(CartItemUpdate):
    food_id: Id


class Destination(Input):
    address: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=8, max_length=350)
    ]


class Checkout(Input):
    address_id: Id
    method: Literal["cod", "mock"]
    expected_total: Decimal | None = Field(None, ge=0, decimal_places=2)


class OrderStatusUpdate(Input):
    status: Literal[
        "accepted",
        "rejected",
        "preparing",
        "ready_for_pickup",
        "out_for_delivery",
        "delivered",
        "cancelled",
        "confirmed",
        "ready",
    ]


class Account(Input):
    active: bool | None = None
    restaurant_id: Id | None = None


class Label(Input):
    name: Name = Field(max_length=60)


class Fees(Input):
    delivery: Decimal = Field(ge=0, le=9999, decimal_places=2)
    tax_percent: Decimal = Field(ge=0, le=100, decimal_places=2)
