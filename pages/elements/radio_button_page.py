"""Страница Radio Button."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage


class RadioButtonPage(BasePage):
    """https://demoqa.com/radio-button."""

    path = "/radio-button"

    def radio(self, option: str) -> Locator:
        """Радиокнопка по подписи: 'Yes', 'Impressive' или 'No'."""
        return self.page.get_by_role("radio", name=option)

    @property
    def result(self) -> Locator:
        """Выбранное значение после клика (`.text-success`)."""
        return self.page.locator(".mt-3 .text-success")

    def select(self, option: str) -> Self:
        self.radio(option).check()
        return self
