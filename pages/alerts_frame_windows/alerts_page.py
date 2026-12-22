"""Страница Alerts — браузерные диалоги alert / confirm / prompt."""

from playwright.sync_api import Locator

from pages.base_page import BasePage

# Timer alert появляется через 5 с.
TIMER_ALERT_TIMEOUT_MS = 7000


class AlertsPage(BasePage):
    """https://demoqa.com/alerts.

    Ответ на диалог даёт одноразовый обработчик (диалог блокирует страницу, поэтому отвечать надо
    сразу), а `expect_event("dialog")` гарантирует, что диалог действительно появился, и отдаёт его текст.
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
        """Нажать кнопку, ответить на диалог и вернуть его сообщение."""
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
