"""Tool Tips page."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage


class ToolTipsPage(BasePage):
    """https://demoqa.com/tool-tips."""

    path = "/tool-tips"

    def open(self) -> Self:
        """The header image loads late and shifts the content: a hover made before that misses its element."""
        super().open()
        self.page.wait_for_load_state("load")
        return self

    @property
    def button(self) -> Locator:
        return self.page.get_by_role("button", name="Hover me to see")

    @property
    def text_field(self) -> Locator:
        return self.page.get_by_placeholder("Hover me to see")

    @property
    def tooltip(self) -> Locator:
        return self.page.get_by_role("tooltip")
