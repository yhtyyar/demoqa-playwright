"""Страница Accordian — раскрывающиеся панели."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage

# Заголовки панелей: тесты ссылаются на них по смыслу, а не по номеру в вёрстке.
SECTIONS = ("What is Lorem Ipsum?", "Where does it come from?", "Why do we use it?")


class AccordionPage(BasePage):
    """https://demoqa.com/accordian.

    Панель — `.accordion-item` с кнопкой-заголовком (`aria-expanded`) и телом `.accordion-collapse`.
    Открытой может быть только одна панель: открытие другой сворачивает текущую.
    """

    path = "/accordian"

    def header(self, title: str) -> Locator:
        return self.page.get_by_role("button", name=title, exact=True)

    def body(self, title: str) -> Locator:
        return self.page.locator(".accordion-item").filter(has=self.header(title)).locator(".accordion-collapse")

    def toggle(self, title: str) -> Self:
        self.header(title).click()
        return self
