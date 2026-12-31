from getpass import getpass

from sqlalchemy import insert, select

from .database import engine
from .model import User
from .security import hash_password


def main():
    with engine.connect() as connection:
        existing_admin = connection.execute(
            select(User.id).where(User.role == "admin").limit(1)
        ).first()

    if existing_admin:
        print("An administrator already exists. No account was created.")
        return

    print("Create the first MOMATO administrator.")
    name = input("Full name: ").strip()
    email = input("Email: ").strip().lower()
    phone = input("Phone: ").strip()
    password = getpass("Password (input hidden): ")
    confirmation = getpass("Confirm password: ")

    if not name or not email or not phone:
        raise SystemExit("Name, email, and phone are required.")

    if password != confirmation:
        raise SystemExit("Passwords do not match.")

    if len(password) < 15 or not password.strip():
        raise SystemExit("Use at least 15 characters including a non-space character.")

    if len(password.encode("utf-8")) > 72:
        raise SystemExit("Password must not exceed 72 UTF-8 bytes.")

    with engine.begin() as connection:
        duplicate = connection.execute(
            select(User.id).where((User.email == email) | (User.phone == phone))
        ).first()

        if duplicate:
            raise SystemExit("That email or phone number is already registered.")

        connection.execute(
            insert(User).values(
                name=name,
                email=email,
                phone=phone,
                password=hash_password(password),
                role="admin",
                restaurant_id=None,
            )
        )

    print("Administrator account created successfully.")
    print("Log in through POST /users/login.")


if __name__ == "__main__":
    main()
