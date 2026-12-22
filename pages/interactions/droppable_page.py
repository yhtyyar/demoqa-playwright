"""Droppable page: jQuery UI drag and drop in four tabs."""

import re
from typing import Self

from playwright.sync_api import Locator, expect

from pages.base_page import BasePage


class DroppablePage(BasePage):
    """https://demoqa.com/droppable.

    The header image loads late and pushes the content down, and jQuery UI initialises the draggables some time
    after the markup is rendered. A drag started before that misses its target, so `open()` waits for the
    `load` event and for the `ui-draggable` class.
    """

    path = "/droppable"

    def open(self) -> Self:
        super().open()
        self.page.wait_for_load_state("load")
        expect(self.page.locator("#draggable")).to_have_class(re.compile(r"\bui-draggable\b"))
        return self

    def open_tab(self, name: str) -> Locator:
        """Switch to the tab and return its panel.

        The panels of all tabs stay in the DOM and some share element ids, so elements are looked up inside the panel.
        """
        self.page.get_by_role("tab", name=name, exact=True).click()
        pane = self.page.get_by_role("tabpanel", name=name, exact=True)
        expect(pane).to_be_visible()
        return pane
