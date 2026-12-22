"""Sortable page: react-dnd lists with native HTML5 drag and drop."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage


class SortablePage(BasePage):
    """https://demoqa.com/sortable."""

    path = "/sortable"

    def open(self) -> Self:
        """The header image loads late and shifts the list down: a drag started before that grabs the wrong item."""
        super().open()
        self.page.wait_for_load_state("load")
        return self

    def open_tab(self, name: str) -> Locator:
        """Switch to the 'List' or 'Grid' tab and return its items in the current order."""
        self.page.get_by_role("tab", name=name, exact=True).click()
        return self.page.get_by_role("tabpanel", name=name, exact=True).locator(".list-group-item")
