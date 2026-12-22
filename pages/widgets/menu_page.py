"""Menu page: a nested menu that opens on hover."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage


class MenuPage(BasePage):
    """https://demoqa.com/menu."""

    path = "/menu"

    def open(self) -> Self:
        """The header image loads late and shifts the content: a hover made before that misses its element."""
        super().open()
        self.page.wait_for_load_state("load")
        return self

    def item(self, name: str) -> Locator:
        return self.page.get_by_role("link", name=name)
