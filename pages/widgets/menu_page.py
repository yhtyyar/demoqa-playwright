"""Menu page: a nested menu that opens on hover."""

from playwright.sync_api import Locator

from pages.base_page import BasePage


class MenuPage(BasePage):
    """https://demoqa.com/menu."""

    path = "/menu"

    def item(self, name: str) -> Locator:
        return self.page.get_by_role("link", name=name)
