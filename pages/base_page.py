"""Base Page Object class."""

from typing import ClassVar, Self

from playwright.sync_api import Page

from config.settings import Settings
from utils.logger import logger


class BasePage:
    """The part common to all pages: address and opening.

    Actions and assertions are made by the test itself through Locator and `expect`, which gives
    Playwright auto-waiting. A Page Object holds the page's locators and scenarios.
    """

    path: ClassVar[str]

    def __init__(self, page: Page) -> None:
        self.page = page

    def open(self) -> Self:
        """Open the page; each page defines its readiness with its own locators."""
        url = f"{Settings.BASE_URL}{self.path}"
        logger.info("Opening page: %s", url)
        self.page.goto(url, wait_until="domcontentloaded")
        return self
