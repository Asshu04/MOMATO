import unittest

from pydantic import ValidationError

from backend.schemas import (
    CartItemCreate,
    CartItemUpdate,
    OrderStatusUpdate,
    UserCreate,
)


class SchemaValidationTests(unittest.TestCase):
    def test_cart_quantity_must_be_between_1_and_99(self):
        self.assertEqual(
            CartItemCreate(food_id=1, quantity=99).quantity,
            99,
        )
        with self.assertRaises(ValidationError):
            CartItemCreate(food_id=1, quantity=100)
        with self.assertRaises(ValidationError):
            CartItemUpdate(quantity=0)

    def test_food_id_must_be_positive(self):
        with self.assertRaises(ValidationError):
            CartItemCreate(food_id=0, quantity=1)

    def test_password_limit_is_measured_in_utf8_bytes(self):
        with self.assertRaises(ValidationError):
            UserCreate(
                name="Test",
                email="test@example.com",
                phone="1234567890",
                password="é" * 37,
            )

    def test_order_status_schema_matches_supported_workflow(self):
        self.assertEqual(
            OrderStatusUpdate(status="ready").status,
            "ready",
        )
        with self.assertRaises(ValidationError):
            OrderStatusUpdate(status="unknown")


if __name__ == "__main__":
    unittest.main()
