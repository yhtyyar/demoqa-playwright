"""Страница Profile приложения Book Store."""

import allure
from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class ProfilePage(BasePage):
    """Page Object для https://demoqa.com/profile."""

    USER_NAME = "#userName-value"
    BOOK_ROWS = ".rt-tbody .rt-tr-group, table tbody tr"
    MODAL_OK = "#closeSmallModal-ok"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @allure.step("UI: открыть профиль")
    def open(self) -> "ProfilePage":
        super().open("/profile")
        return self

    @property
    def user_name(self) -> Locator:
        return self.page.locator(self.USER_NAME)

    def book_link(self, title: str) -> Locator:
        return self.page.get_by_role("link", name=title, exact=True)

    @allure.step("UI: удалить книгу {isbn} из коллекции")
    def delete_book(self, isbn: str) -> "ProfilePage":
        self.click(self.page.locator(f"#delete-record-{isbn}"))
        # После подтверждения в модалке demoqa показывает alert «Book deleted.»
        self.page.once("dialog", lambda dialog: dialog.accept())
        self.click(self.page.locator(self.MODAL_OK))
        return self
