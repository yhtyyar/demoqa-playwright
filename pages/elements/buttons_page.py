"""Buttons page: three kinds of clicks."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage


class ButtonsPage(BasePage):
    """https://demoqa.com/buttons."""

    path = "/buttons"

    @property
    def click_button(self) -> Locator:
        return self.page.get_by_role("button", name="Click Me", exact=True)

    @property
    def double_click_button(self) -> Locator:
        return self.page.get_by_role("button", name="Double Click Me")

    @property
    def right_click_button(self) -> Locator:
        return self.page.get_by_role("button", name="Right Click Me")

    @property
    def click_message(self) -> Locator:
        return self.page.locator("#dynamicClickMessage")

    @property
    def double_click_message(self) -> Locator:
        return self.page.locator("#doubleClickMessage")

    @property
    def right_click_message(self) -> Locator:
        return self.page.locator("#rightClickMessage")

    def perform_click(self) -> Self:
        self.click_button.click()
        return self

    def perform_double_click(self) -> Self:
        self.double_click_button.dblclick()
        return self

    def perform_right_click(self) -> Self:
        self.right_click_button.click(button="right")
        return self
