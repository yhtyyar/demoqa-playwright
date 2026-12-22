"""Browser Windows page: new tabs and windows."""

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class BrowserWindowsPage(BasePage):
    """https://demoqa.com/browser-windows."""

    path = "/browser-windows"

    @property
    def new_tab_button(self) -> Locator:
        return self.page.locator("#tabButton")

    @property
    def new_window_button(self) -> Locator:
        return self.page.locator("#windowButton")

    def _open_popup(self, button: Locator) -> Page:
        with self.page.context.expect_page() as popup:
            button.click()
        return popup.value

    def open_new_tab(self) -> Page:
        """The tab is closed together with the test context."""
        return self._open_popup(self.new_tab_button)

    def open_new_window(self) -> Page:
        return self._open_popup(self.new_window_button)
