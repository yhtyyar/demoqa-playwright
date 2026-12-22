"""Главная страница: доступность сайта. Остальные smoke-сценарии помечены `@pytest.mark.smoke` в своих модулях."""

import allure
import pytest
from playwright.sync_api import Page, expect

from config.settings import Settings


@allure.feature("Home")
@pytest.mark.smoke
def test_homepage_loads(page: Page) -> None:
    response = page.goto(Settings.BASE_URL)

    assert response is not None, "Нет ответа от главной страницы"
    assert response.ok, f"Главная страница вернула ошибку: {response.status}"
    expect(page.locator(".category-cards")).to_be_visible()
