"""Страница Dynamic Properties — свойства элементов, меняющиеся через 5 секунд."""

from playwright.sync_api import Locator

from pages.base_page import BasePage

# Страница меняет свойства через 5 с; ожидание с запасом, но без sleep.
DELAY_TIMEOUT_MS = 7000


class DynamicPropertiesPage(BasePage):
    """https://demoqa.com/dynamic-properties."""

    path = "/dynamic-properties"

    @property
    def enable_after_button(self) -> Locator:
        """Неактивна, пока не пройдёт 5 с."""
        return self.page.locator("#enableAfter")

    @property
    def color_change_button(self) -> Locator:
        """Через 5 с меняет цвет текста и получает класс `text-danger`."""
        return self.page.locator("#colorChange")

    @property
    def visible_after_button(self) -> Locator:
        """Отсутствует в DOM, пока не пройдёт 5 с."""
        return self.page.locator("#visibleAfter")
