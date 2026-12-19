"""Тестовые данные для DemoQA.

Фабрики возвращают новый набор данных на каждый вызов: тесты не делят
состояние, а повторный прогон не упирается в уже созданные записи.
"""

import uuid

from faker import Faker

fake = Faker()


class TestData:
    """Фабрики тестовых данных."""

    @staticmethod
    def textbox() -> dict:
        return {
            "full_name": fake.name(),
            "email": fake.email(),
            "current_address": fake.address().replace("\n", ", "),
            "permanent_address": fake.address().replace("\n", ", "),
        }

    @staticmethod
    def webtable_record() -> dict:
        return {
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "email": fake.email(),
            "age": str(fake.random_int(min=18, max=65)),
            "salary": str(fake.random_int(min=1000, max=10000)),
            "department": fake.random_element(["Engineering", "Sales", "Marketing", "HR"]),
        }

    @staticmethod
    def practice_form() -> dict:
        return {
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "email": fake.email(),
            "mobile": str(fake.random_int(min=1000000000, max=9999999999)),
            "subjects": ["Maths", "Physics"],
            "hobbies": ["Sports", "Reading"],
            "address": fake.address().replace("\n", ", "),
            "state": "NCR",
            "city": "Delhi",
        }

    @staticmethod
    def bookstore_credentials() -> dict:
        """Уникальный логин и пароль, проходящий политику demoqa
        (≥ 8 символов, верхний и нижний регистр, цифра, спецсимвол)."""
        return {
            "username": f"qa_{fake.user_name()}_{uuid.uuid4().hex[:8]}",
            # faker.password() иногда даёт спецсимвол, который demoqa не принимает, поэтому
            # собираем пароль по правилам политики: по символу каждого класса + случайный хвост.
            "password": fake.random_uppercase_letter()
            + fake.random_lowercase_letter()
            + str(fake.random_digit())
            + fake.random_element("!@#$%")
            + fake.lexify("????????"),
        }

    # Ожидаемые сообщения
    EXPECTED_MESSAGES: dict = {
        "textbox": "Name, Email, Current Address, Permanent Address",
        "radio_yes": "Yes",
        "radio_impressive": "Impressive",
        "radio_no": "No",
        "button_click": "You have done a dynamic click",
        "button_double_click": "You have done a double click",
        "button_right_click": "You have done a right click",
    }
