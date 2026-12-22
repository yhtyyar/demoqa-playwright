"""Страница Links — простые ссылки и ссылки, делающие API-запрос."""

from playwright.sync_api import Locator, Page, Response

from pages.base_page import BasePage


class LinksPage(BasePage):
    """https://demoqa.com/links.

    Две группы ссылок: «Home» открывает demoqa.com в новой вкладке; остальные делают
    запрос к API, ответ которого страница показывает в `#linkResponse`.
    """

    path = "/links"

    @property
    def home_link(self) -> Locator:
        return self.page.locator("#simpleLink")

    @property
    def response_message(self) -> Locator:
        return self.page.locator("#linkResponse")

    def open_home_in_new_tab(self) -> Page:
        """Кликнуть Home и вернуть открывшуюся вкладку (закрывает её фикстура context)."""
        with self.page.context.expect_page() as new_page:
            self.home_link.click()
        return new_page.value

    def click_api_link(self, link_id: str) -> Response:
        """Кликнуть ссылку и вернуть реальный HTTP-ответ, который она вызвала."""
        with self.page.expect_response(lambda r: r.url.endswith(f"/{link_id}")) as response:
            self.page.locator(f"#{link_id}").click()
        return response.value
