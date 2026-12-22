"""Login page (Book Store)."""

from typing import Self

import allure

from pages.base_page import BasePage


class LoginPage(BasePage):
    """https://demoqa.com/login."""

    path = "/login"

    @allure.step("UI: open the login page")
    def open(self) -> Self:
        return super().open()

    # Not @allure.step: the decorator would record the password as a step parameter in the public report.
    def login(self, username: str, password: str) -> None:
        with allure.step(f"UI: log in as {username}"):
            self.page.locator("#userName").fill(username)
            self.page.locator("#password").fill(password)
            self.page.locator("#login").click()
