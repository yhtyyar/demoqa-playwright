"""Dynamic Properties page: element properties that change after 5 seconds."""

from playwright.sync_api import Locator

from pages.base_page import BasePage

# The page changes properties after 5 s; the wait has headroom but uses no sleep.
DELAY_TIMEOUT_MS = 7000


class DynamicPropertiesPage(BasePage):
    """https://demoqa.com/dynamic-properties."""

    path = "/dynamic-properties"

    @property
    def enable_after_button(self) -> Locator:
        """Disabled until 5 s have passed."""
        return self.page.locator("#enableAfter")

    @property
    def color_change_button(self) -> Locator:
        """After 5 s changes the text colour and gets the `text-danger` class."""
        return self.page.locator("#colorChange")

    @property
    def visible_after_button(self) -> Locator:
        """Absent from the DOM until 5 s have passed."""
        return self.page.locator("#visibleAfter")
