from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import IntegrityError

from ..database import engine
from ..dependencies import (
    ensure_restaurant_access,
    require_roles,
)
from ..model import Food, Restaurant
from ..schemas import (
    FoodCreate,
    FoodUpdate,
    RestaurantCreate,
    RestaurantUpdate,
)

app = APIRouter()


@app.post("/restaurants", status_code=201)
def create_restaurant(
    restaurant: RestaurantCreate,
    current_user: dict = Depends(require_roles("admin")),
):
    try:
        with engine.begin() as connection:
            result = connection.execute(
                insert(Restaurant).values(
                    name=restaurant.name,
                    location=restaurant.location,
                    phone=restaurant.phone,
                )
            )

            primary_key = result.inserted_primary_key

            if primary_key is None:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to retrieve the created restaurant ID",
                )

            restaurant_id = primary_key[0]

            created_restaurant = (
                connection.execute(
                    select(Restaurant.__table__).where(Restaurant.id == restaurant_id)
                )
                .mappings()
                .first()
            )

            if created_restaurant is None:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to retrieve the created restaurant",
                )

            return dict(created_restaurant)

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Could not create restaurant because of a database constraint",
        )


@app.get("/restaurants")
def get_restaurants(q: str = ""):
    with engine.connect() as connection:
        restaurants = (
            connection.execute(
                select(Restaurant.__table__).where(
                    Restaurant.name.icontains(q, autoescape=True)
                )
            )
            .mappings()
            .all()
        )

        return [dict(restaurant) for restaurant in restaurants]


@app.get("/restaurants/{restaurant_id}")
def get_restaurant(restaurant_id: int):
    with engine.connect() as connection:
        restaurant = (
            connection.execute(
                select(Restaurant.__table__).where(Restaurant.id == restaurant_id)
            )
            .mappings()
            .first()
        )

        if restaurant is None:
            raise HTTPException(
                status_code=404,
                detail="Restaurant not found",
            )

        return dict(restaurant)


@app.put("/restaurants/{restaurant_id}")
def update_restaurant(
    restaurant_id: int,
    restaurant: RestaurantUpdate,
    current_user: dict = Depends(require_roles("admin")),
):
    changes = restaurant.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one field to update",
        )

    with engine.begin() as connection:
        existing = connection.execute(
            select(Restaurant.id).where(Restaurant.id == restaurant_id)
        ).first()

        if existing is None:
            raise HTTPException(
                status_code=404,
                detail="Restaurant not found",
            )

        connection.execute(
            update(Restaurant).where(Restaurant.id == restaurant_id).values(**changes)
        )

        updated_restaurant = (
            connection.execute(
                select(Restaurant.__table__).where(Restaurant.id == restaurant_id)
            )
            .mappings()
            .first()
        )

        if updated_restaurant is None:
            raise HTTPException(
                status_code=500,
                detail="Failed to retrieve the updated restaurant",
            )

        return dict(updated_restaurant)


@app.delete("/restaurants/{restaurant_id}")
def delete_restaurant(
    restaurant_id: int,
    current_user: dict = Depends(require_roles("admin")),
):
    with engine.begin() as connection:
        result = connection.execute(
            update(Restaurant)
            .values(available=False)
            .where(Restaurant.id == restaurant_id)
        )

        if result.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Restaurant not found",
            )

        return {"message": "Restaurant closed"}


# =========================================================
# FOOD ENDPOINTS
# ADMIN + ASSIGNED RESTAURANT STAFF
# =========================================================


@app.post("/foods", status_code=201)
def create_food(
    food: FoodCreate,
    current_user: dict = Depends(require_roles("admin", "restaurant_staff")),
):
    if food.price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Food price must be greater than zero",
        )

    with engine.begin() as connection:
        restaurant = connection.execute(
            select(Restaurant.id).where(Restaurant.id == food.restaurant_id)
        ).first()

        if restaurant is None:
            raise HTTPException(
                status_code=404,
                detail="Restaurant not found",
            )

        ensure_restaurant_access(
            current_user,
            food.restaurant_id,
        )

        result = connection.execute(
            insert(Food).values(
                name=food.name,
                category_id=food.category_id,
                description=food.description,
                price=food.price,
                restaurant_id=food.restaurant_id,
            )
        )

        primary_key = result.inserted_primary_key

        if primary_key is None:
            raise HTTPException(
                status_code=500,
                detail="Failed to retrieve the created food ID",
            )

        food_id = primary_key[0]

        created_food = (
            connection.execute(select(Food.__table__).where(Food.id == food_id))
            .mappings()
            .first()
        )

        if created_food is None:
            raise HTTPException(
                status_code=500,
                detail="Failed to retrieve the created food",
            )

        return dict(created_food)


@app.get("/foods")
def get_foods(
    restaurant_id: int | None = None, q: str = "", category_id: int | None = None
):
    query = select(Food.__table__).where(Food.name.icontains(q, autoescape=True))
    if category_id:
        query = query.where(Food.category_id == category_id)

    if restaurant_id is not None:
        query = query.where(Food.restaurant_id == restaurant_id)

    with engine.connect() as connection:
        foods = connection.execute(query).mappings().all()

        return [dict(food) for food in foods]


@app.get("/foods/{food_id}")
def get_food(food_id: int):
    with engine.connect() as connection:
        food = (
            connection.execute(select(Food.__table__).where(Food.id == food_id))
            .mappings()
            .first()
        )

        if food is None:
            raise HTTPException(
                status_code=404,
                detail="Food not found",
            )

        return dict(food)


@app.put("/foods/{food_id}")
def update_food(
    food_id: int,
    food: FoodUpdate,
    current_user: dict = Depends(require_roles("admin", "restaurant_staff")),
):
    changes = food.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one field to update",
        )

    if changes.get("price") is not None and changes["price"] <= 0:
        raise HTTPException(
            status_code=400,
            detail="Food price must be greater than zero",
        )

    with engine.begin() as connection:
        existing_food = (
            connection.execute(select(Food.__table__).where(Food.id == food_id))
            .mappings()
            .first()
        )

        if existing_food is None:
            raise HTTPException(
                status_code=404,
                detail="Food not found",
            )

        ensure_restaurant_access(
            current_user,
            existing_food["restaurant_id"],
        )

        connection.execute(update(Food).where(Food.id == food_id).values(**changes))

        updated_food = (
            connection.execute(select(Food.__table__).where(Food.id == food_id))
            .mappings()
            .first()
        )

        if updated_food is None:
            raise HTTPException(
                status_code=500,
                detail="Failed to retrieve the updated food",
            )

        return dict(updated_food)


@app.delete("/foods/{food_id}")
def delete_food(
    food_id: int,
    current_user: dict = Depends(require_roles("admin", "restaurant_staff")),
):
    with engine.begin() as connection:
        existing_food = (
            connection.execute(select(Food.__table__).where(Food.id == food_id))
            .mappings()
            .first()
        )

        if existing_food is None:
            raise HTTPException(
                status_code=404,
                detail="Food not found",
            )

        ensure_restaurant_access(
            current_user,
            existing_food["restaurant_id"],
        )

        result = connection.execute(delete(Food).where(Food.id == food_id))

        if result.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Food not found",
            )

        return {"message": "Food deleted successfully"}
