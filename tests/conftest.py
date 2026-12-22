"""Фикстуры для тестового пакета."""

from typing import Any

import allure
import pytest
from playwright.sync_api import BrowserContext

from config.settings import Settings


@pytest.fixture
def logged_in_context(context: BrowserContext, api_user: dict[str, Any]) -> BrowserContext:
    """Сессия пользователя без UI-логина: те же cookies, что ставит форма /login.

    Логин через форму проверяется один раз в своём тесте; остальным тестам он
    нужен только как предусловие, поэтому его заменяет API — быстрее и стабильнее.
    """
    with allure.step(f"Precondition: сессия {api_user['username']} в cookies"):
        context.add_cookies(
            [
                {"name": name, "value": api_user[key], "url": Settings.BASE_URL}
                for name, key in (
                    ("userID", "user_id"),
                    ("userName", "username"),
                    ("token", "token"),
                    ("expires", "expires"),
                )
            ]
        )
    return context
