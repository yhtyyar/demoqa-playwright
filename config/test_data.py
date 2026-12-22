"""Test data for DemoQA.

Factories return a new data set on every call: tests share no state,
and a rerun does not collide with records that already exist.
"""

import uuid
from typing import Any, ClassVar

from faker import Faker

fake = Faker()


class TestData:
    """Test data factories."""

    @staticmethod
    def textbox() -> dict[str, Any]:
        return {
            "full_name": fake.name(),
            "email": fake.email(),
            "current_address": fake.address().replace("\n", ", "),
            "permanent_address": fake.address().replace("\n", ", "),
        }

    @staticmethod
    def webtable_record() -> dict[str, Any]:
        return {
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "email": fake.email(),
            "age": str(fake.random_int(min=18, max=65)),
            "salary": str(fake.random_int(min=1000, max=10000)),
            "department": fake.random_element(["Engineering", "Sales", "Marketing", "HR"]),
        }

    @staticmethod
    def practice_form() -> dict[str, Any]:
        return {
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "email": fake.email(),
            "mobile": str(fake.random_int(min=1000000000, max=9999999999)),
            "gender": fake.random_element(["Male", "Female", "Other"]),
            "birth_date": fake.date_of_birth(minimum_age=18, maximum_age=60),
            "subjects": ["Maths", "Physics"],
            "hobbies": ["Sports", "Reading"],
            "address": fake.address().replace("\n", ", "),
            "state": "NCR",
            "city": "Delhi",
        }

    @staticmethod
    def bookstore_credentials() -> dict[str, Any]:
        """A unique username and a password that satisfies the demoqa policy
        (at least 8 characters, upper and lower case, a digit, a special character)."""
        return {
            "username": f"qa_{fake.user_name()}_{uuid.uuid4().hex[:8]}",
            # faker.password() sometimes yields a special character demoqa rejects, so the password
            # is built by the policy: one character of each class plus a random tail.
            "password": fake.random_uppercase_letter()
            + fake.random_lowercase_letter()
            + str(fake.random_digit())
            + fake.random_element("!@#$%")
            + fake.lexify("????????"),
        }

    # Texts shown by the site: compared with the exact value, not just «non-empty».
    EXPECTED_MESSAGES: ClassVar[dict[str, str]] = {
        "button_click": "You have done a dynamic click",
        "button_double_click": "You have done a double click",
        "button_right_click": "You have done a right click",
        "alert": "You clicked a button",
        "timer_alert": "This alert appeared after 5 seconds",
        "confirm": "Do you confirm action?",
        "confirm_ok": "You selected Ok",
        "confirm_cancel": "You selected Cancel",
        "prompt": "Please enter your name",
        "sample_page": "This is a sample page",
    }
