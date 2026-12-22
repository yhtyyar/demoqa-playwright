"""Alerts page: browser dialogs alert / confirm / prompt."""

from playwright.sync_api import Locator

from pages.base_page import BasePage

# The timer alert appears after 5 s.
TIMER_ALERT_TIMEOUT_MS = 7000


class AlertsPage(BasePage):
    """https://demoqa.com/alerts.

    A one-shot handler answers the dialog (a dialog blocks the page, so it must be answered
    immediately), while `expect_event("dialog")` guarantees the dialog really appeared and returns its text.
    """

    path = "/alerts"

    @property
    def alert_button(self) -> Locator:
        return self.page.locator("#alertButton")

    @property
    def timer_alert_button(self) -> Locator:
        return self.page.locator("#timerAlertButton")

    @property
    def confirm_button(self) -> Locator:
        return self.page.locator("#confirmButton")

    @property
    def prompt_button(self) -> Locator:
        return self.page.locator("#promtButton")

    @property
    def confirm_result(self) -> Locator:
        return self.page.locator("#confirmResult")

    @property
    def prompt_result(self) -> Locator:
        return self.page.locator("#promptResult")

    def _answer(self, button: Locator, *, accept: bool, text: str | None = None, timeout: float | None = None) -> str:
        """Click the button, answer the dialog and return its message."""
        self.page.once("dialog", lambda dialog: dialog.accept(text) if accept else dialog.dismiss())
        with self.page.expect_event("dialog", timeout=timeout) as dialog_info:
            button.click()
        message: str = dialog_info.value.message
        return message

    def accept_alert(self) -> str:
        return self._answer(self.alert_button, accept=True)

    def accept_timer_alert(self) -> str:
        return self._answer(self.timer_alert_button, accept=True, timeout=TIMER_ALERT_TIMEOUT_MS)

    def answer_confirm(self, *, accept: bool) -> str:
        return self._answer(self.confirm_button, accept=accept)

    def answer_prompt(self, text: str) -> str:
        return self._answer(self.prompt_button, accept=True, text=text)
