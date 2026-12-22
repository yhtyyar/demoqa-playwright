"""Страница Modal Dialogs — модальные окна Bootstrap."""

from playwright.sync_api import Locator

from pages.base_page import BasePage


class ModalDialogsPage(BasePage):
    """https://demoqa.com/modal-dialogs."""

    path = "/modal-dialogs"

    @property
    def small_modal_button(self) -> Locator:
        return self.page.locator("#showSmallModal")

    @property
    def large_modal_button(self) -> Locator:
        return self.page.locator("#showLargeModal")

    @property
    def modal(self) -> Locator:
        return self.page.get_by_role("dialog")

    @property
    def title(self) -> Locator:
        return self.modal.locator(".modal-title")

    @property
    def body(self) -> Locator:
        return self.modal.locator(".modal-body")

    @property
    def close_button(self) -> Locator:
        return self.modal.locator(".modal-footer").get_by_role("button", name="Close")
