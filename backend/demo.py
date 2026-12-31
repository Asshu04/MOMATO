"""Explicit local sample data. Safe to rerun on a populated database."""

import secrets


def main(*, passwords=None):
    from sqlalchemy import insert, select

    from .database import engine

    from .model import Category, Food, Restaurant, User
    from .security import hash_password

    credentials = []
    with engine.begin() as c:
        if not c.scalar(select(User.id).limit(1)) and not c.scalar(
            select(Restaurant.id).limit(1)
        ):
            menus = [
                (
                    "Crust & Co.",
                    "Patia",
                    "Pizza",
                    [
                        ("Margherita pizza", 249, "Basil, fresh mozzarella and tomato"),
                        (
                            "Roasted pepper pizza",
                            299,
                            "Sweet peppers, olives and chilli oil",
                        ),
                    ],
                ),
                (
                    "Bun Theory",
                    "Saheed Nagar",
                    "Burgers",
                    [
                        (
                            "Smoky paneer burger",
                            179,
                            "Grilled paneer, slaw and chipotle",
                        ),
                        ("Classic chicken burger", 199, "Crisp lettuce and house mayo"),
                    ],
                ),
                (
                    "The Curry House",
                    "Jayadev Vihar",
                    "Indian",
                    [
                        ("Butter chicken", 299, "Slow-cooked tomato gravy"),
                        ("Paneer masala", 259, "Cottage cheese, ginger and spices"),
                    ],
                ),
                (
                    "Pasta Social",
                    "Patia",
                    "Pasta",
                    [
                        ("Pesto penne", 229, "Basil, pine nuts and olive oil"),
                        ("Pomodoro pasta", 199, "Garlic, tomato and herbs"),
                    ],
                ),
                (
                    "Sugar Loop",
                    "Khandagiri",
                    "Desserts",
                    [("Glazed doughnuts", 129, "Two hand-dipped rings")],
                ),
            ]
            first_id = None
            for n, (name, area, kind, dishes) in enumerate(menus, 1):
                rid = c.execute(
                    insert(Restaurant).values(
                        name=name, location=area, phone=f"000000010{n}"
                    )
                ).inserted_primary_key[0]
                first_id = first_id or rid
                cid = c.execute(
                    insert(Category).values(name=kind)
                ).inserted_primary_key[0]
                for dish, price, desc in dishes:
                    c.execute(
                        insert(Food).values(
                            name=dish,
                            price=price,
                            description=desc,
                            restaurant_id=rid,
                            category_id=cid,
                        )
                    )
            for n, role in enumerate(["admin", "restaurant_staff"]):
                password = passwords[n] if passwords else secrets.token_urlsafe(14)
                email = ("staff" if n else "admin") + "@demo.test"
                c.execute(
                    insert(User).values(
                        name=role,
                        email=email,
                        phone=f"000000000{n}",
                        password=hash_password(password),
                        role=role,
                        restaurant_id=first_id if n else None,
                    )
                )
                credentials.append((email, password))
    if passwords:
        return
    if not credentials:
        print("Data present. Skipped sample accounts and menus.")
    for email, password in credentials:
        print("Save this local login:", email, password)


if __name__ == "__main__":
    main()
