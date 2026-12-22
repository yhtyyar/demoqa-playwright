"""Progress Bar page: a bar that fills in about ten seconds."""

import re

from playwright.sync_api import Locator

from pages.base_page import BasePage

# The bar needs about 10 s to fill; the wait has headroom for a slow run.
FILL_TIMEOUT_MS = 30_000


class ProgressBarPage(BasePage):
    """https://demoqa.com/progress-bar."""

    path = "/progress-bar"

    @property
    def bar(self) -> Locator:
        return self.page.get_by_role("progressbar")

    @property
    def start_stop_button(self) -> Locator:
        """One button that reads 'Start' while idle and 'Stop' while the bar is filling."""
        return self.page.get_by_role("button", name=re.compile(r"^(Start|Stop)$"))

    @property
    def reset_button(self) -> Locator:
        return self.page.get_by_role("button", name="Reset")
