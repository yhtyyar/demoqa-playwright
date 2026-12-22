"""Страница Profile (Book Store) — коллекция книг пользователя."""

from typing import Self

import allure
from playwright.sync_api import Locator

from pages.base_page import BasePage


class ProfilePage(BasePage):
    """https://demoqa.com/profile."""

    path = "/profile"

    @allure.step("UI: открыть профиль")
    def open(self) -> Self:
        return super().open()

    @property
    def user_name(self) -> Locator:
        return self.page.locator("#userName-value")

    def book_link(self, title: str) -> Locator:
        return self.page.get_by_role("link", name=title, exact=True)

    @allure.step("UI: удалить книгу {isbn} из профиля")
    def delete_book(self, isbn: str) -> Self:
        self.page.locator(f"#delete-record-{isbn}").click()
        # Подтверждение в модалке demoqa завершается alert «Book deleted.»: обработчик принимает его,
        # а expect_event гарантирует, что диалог действительно появился.
        self.page.once("dialog", lambda dialog: dialog.accept())
        with self.page.expect_event("dialog"):
            self.page.locator("#closeSmallModal-ok").click()
        return self
