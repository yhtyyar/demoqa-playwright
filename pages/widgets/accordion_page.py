"""Accordian page: collapsible panels."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage

# Panel headings: tests refer to them by meaning, not by position in the markup.
SECTIONS = ("What is Lorem Ipsum?", "Where does it come from?", "Why do we use it?")


class AccordionPage(BasePage):
    """https://demoqa.com/accordian.

    A panel is an `.accordion-item` with a heading button (`aria-expanded`) and an `.accordion-collapse` body.
    Only one panel can be open: opening another collapses the current one.
    """

    path = "/accordian"

    def header(self, title: str) -> Locator:
        return self.page.get_by_role("button", name=title, exact=True)

    def body(self, title: str) -> Locator:
        return self.page.locator(".accordion-item").filter(has=self.header(title)).locator(".accordion-collapse")

    def toggle(self, title: str) -> Self:
        self.header(title).click()
        return self
