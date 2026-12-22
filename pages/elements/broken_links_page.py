"""Broken Links - Images page: a valid and a broken link, a valid and a broken image."""

from playwright.sync_api import Locator

from pages.base_page import BasePage

# Targets the page is expected to link to; tests check the href first and only then the status of the target.
VALID_LINK_URL = "http://demoqa.com"
BROKEN_LINK_URL = "http://the-internet.herokuapp.com/status_codes/500"
VALID_IMAGE_SRC = "/images/Toolsqa.jpg"
BROKEN_IMAGE_SRC = "/images/Toolsqa_1.jpg"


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
        return self.page.locator(f'img[src="{VALID_IMAGE_SRC}"]')

    @property
    def broken_image(self) -> Locator:
        return self.page.locator(f'img[src="{BROKEN_IMAGE_SRC}"]')
