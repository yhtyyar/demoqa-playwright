"""Auto Complete page: a multi-value and a single-value colour input."""

from playwright.sync_api import Locator

from pages.base_page import BasePage


class AutoCompletePage(BasePage):
    """https://demoqa.com/auto-complete."""

    path = "/auto-complete"

    @property
    def multiple_input(self) -> Locator:
        return self.page.locator("#autoCompleteMultipleInput")

    @property
    def multiple_values(self) -> Locator:
        return self.page.locator("#autoCompleteMultipleContainer .auto-complete__multi-value__label")

    @property
    def single_input(self) -> Locator:
        return self.page.locator("#autoCompleteSingleInput")

    @property
    def single_value(self) -> Locator:
        return self.page.locator("#autoCompleteSingleContainer .auto-complete__single-value")

    def suggestion(self, name: str) -> Locator:
        return self.page.get_by_role("option", name=name, exact=True)

    def remove_value(self, name: str) -> Locator:
        """The cross on a selected colour chip."""
        return self.page.get_by_role("button", name=f"Remove {name}")
