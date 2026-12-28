"""Login page (Book Store)."""

from typing import Self

import allure
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Locator

from pages.base_page import BasePage


class PasswordEntryError(PlaywrightError):
    """The password could not be typed. Raised without Playwright's call log, which quotes the value of `fill`."""


class LoginPage(BasePage):
    """https://demoqa.com/login."""

    path = "/login"

    @allure.step("UI: open the login page")
    def open(self) -> Self:
        return super().open()

    @property
    def username_field(self) -> Locator:
        return self.page.locator("#userName")

    @property
    def password_field(self) -> Locator:
        return self.page.locator("#password")

    @property
    def login_button(self) -> Locator:
        return self.page.locator("#login")

    @property
    def error_message(self) -> Locator:
        return self.page.locator("#output")

    # Not @allure.step: the decorator would record the password as a step parameter in the public report.
    def login(self, username: str, password: str) -> None:
        with allure.step(f"UI: log in as {username}"):
            self.username_field.fill(username)
            try:
                self.password_field.fill(password)
            except PlaywrightError as exc:
                # `from None`: the chained original would put the password back into the report.
                raise PasswordEntryError(f"{self.page.url}: password field: {str(exc).splitlines()[0]}") from None
            self.login_button.click()
