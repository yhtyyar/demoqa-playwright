"""Links page: plain links and links that make an API request."""

from playwright.sync_api import Locator, Page, Response

from pages.base_page import BasePage


class LinksPage(BasePage):
    """https://demoqa.com/links.

    Two groups of links: «Home» opens demoqa.com in a new tab; the others make
    an API request whose response the page shows in `#linkResponse`.
    """

    path = "/links"

    @property
    def home_link(self) -> Locator:
        return self.page.locator("#simpleLink")

    @property
    def response_message(self) -> Locator:
        return self.page.locator("#linkResponse")

    def open_home_in_new_tab(self) -> Page:
        """Click Home and return the opened tab (closed by the context fixture)."""
        with self.page.context.expect_page() as new_page:
            self.home_link.click()
        return new_page.value

    def click_api_link(self, link_id: str) -> Response:
        """Click the link and return the real HTTP response it triggered."""
        with self.page.expect_response(lambda r: r.url.endswith(f"/{link_id}")) as response:
            self.page.locator(f"#{link_id}").click()
        return response.value
