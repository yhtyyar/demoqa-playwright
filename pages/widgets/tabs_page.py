"""Tabs page."""

from playwright.sync_api import Locator

from pages.base_page import BasePage


class TabsPage(BasePage):
    """https://demoqa.com/tabs."""

    path = "/tabs"

    def tab(self, name: str) -> Locator:
        return self.page.get_by_role("tab", name=name, exact=True)

    def panel(self, name: str) -> Locator:
        """Panel of the tab with this name; every panel stays in the DOM and only the active one is visible."""
        return self.page.get_by_role("tabpanel", name=name, exact=True)
