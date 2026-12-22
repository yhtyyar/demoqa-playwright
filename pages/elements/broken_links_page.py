"""Broken Links - Images page: a valid and a broken link, a valid and a broken image."""

from playwright.sync_api import Locator

from pages.base_page import BasePage


class BrokenLinksPage(BasePage):
    """https://demoqa.com/broken."""

    path = "/broken"

    @property
    def valid_link(self) -> Locator:
        return self.page.get_by_role("link", name="Click Here for Valid Link")

    @property
    def broken_link(self) -> Locator:
        return self.page.get_by_role("link", name="Click Here for Broken Link")

    # The images have no alt text or role name: only the file name in `src` tells them apart.
    @property
    def valid_image(self) -> Locator:
        return self.page.locator('img[src$="/images/Toolsqa.jpg"]')

    @property
    def broken_image(self) -> Locator:
        return self.page.locator('img[src$="/images/Toolsqa_1.jpg"]')
