"""Base Page Object class."""

from typing import ClassVar, Self

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page, expect

from config.settings import Settings
from utils.logger import logger

# The application shell is rendered by JavaScript. When demoqa resets the connection for the bundle, the page
# stays blank, so the wait is longer than a regular `expect` but still bounded.
APP_READY_TIMEOUT_MS = 15_000


class SiteUnavailableError(Exception):
    """demoqa did not deliver a working page: navigation failed or the application never rendered.

    An infrastructure problem, not a product defect: CI reruns it and Allure files it under «Site unavailable».
    """


class BasePage:
    """The part common to all pages: address and opening.

    Actions and assertions are made by the test itself through Locator and `expect`, which gives
    Playwright auto-waiting. A Page Object holds the page's locators and scenarios.
    """

    path: ClassVar[str]

    def __init__(self, page: Page) -> None:
        self.page = page

    def open(self) -> Self:
        """Open the page and make sure the application rendered; each page adds its own readiness locators."""
        self.navigate()
        return self.wait_for_app()

    def navigate(self, path: str | None = None) -> Self:
        """Go to the page (or to `path`) without waiting for the application: for tests where that is the point."""
        url = f"{Settings.BASE_URL}{path or self.path}"
        logger.info("Opening page: %s", url)
        try:
            self.page.goto(url, wait_until="domcontentloaded")
        except PlaywrightError as exc:
            raise SiteUnavailableError(f"{url}: {str(exc).splitlines()[0]}") from None
        return self

    def wait_for_app(self) -> Self:
        """Wait for the header, which every demoqa page renders; a blank page means the site failed to deliver it.

        The logo has no reserved size: when it finishes loading, the whole page jumps down by its height. A click made
        in that moment lands on a neighbouring element (Firefox on a slow runner, ~50 ms window), so the page counts
        as ready only when the logo is loaded.
        """
        banner = self.page.get_by_role("banner")
        try:
            expect(banner).to_be_visible(timeout=APP_READY_TIMEOUT_MS)
            expect(banner.get_by_role("img")).to_have_js_property("complete", True, timeout=APP_READY_TIMEOUT_MS)
        except AssertionError:
            raise SiteUnavailableError(f"{self.page.url}: the application did not render") from None
        return self
