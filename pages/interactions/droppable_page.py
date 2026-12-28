"""Droppable page: jQuery UI drag and drop in four tabs."""

import re
from typing import Self

from playwright.sync_api import Locator, expect

from pages.base_page import BasePage, SiteUnavailableError


class DroppablePage(BasePage):
    """https://demoqa.com/droppable.

    jQuery UI initialises the draggables some time after the markup is rendered. A drag started before that
    misses its target, so `open()` waits for the `ui-draggable` class. If jQuery UI never initialises, its script
    did not load (the site drops connections now and then), which is an unavailable site and not a failed check.
    """

    path = "/droppable"

    def open(self) -> Self:
        super().open()
        try:
            expect(self.page.locator("#draggable")).to_have_class(re.compile(r"\bui-draggable\b"))
        except AssertionError:
            raise SiteUnavailableError(f"{self.page.url}: jQuery UI did not initialise the draggables") from None
        return self

    def open_tab(self, name: str) -> Locator:
        """Switch to the tab and return its panel.

        The panels of all tabs stay in the DOM and some share element ids, so elements are looked up inside the panel.
        """
        self.page.get_by_role("tab", name=name, exact=True).click()
        pane = self.page.get_by_role("tabpanel", name=name, exact=True)
        expect(pane).to_be_visible()
        return pane

    def accept_target(self, pane: Locator) -> Locator:
        """The drop box of the 'Accept' panel, once jQuery UI has made it droppable.

        The panel is initialised apart from the first one, so `open()` does not cover it. A drag made before
        that ends over a plain div: the drop is lost, and a rejection would look right for the wrong reason.
        """
        target = pane.locator(".drop-box")
        expect(target).to_have_class(re.compile(r"\bui-droppable\b"))
        return target
