"""Страница Text Box — форма ввода текстовых данных."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage


class TextBoxPage(BasePage):
    """https://demoqa.com/text-box."""

    path = "/text-box"

    @property
    def full_name(self) -> Locator:
        return self.page.locator("#userName")

    @property
    def email(self) -> Locator:
        return self.page.locator("#userEmail")

    @property
    def current_address(self) -> Locator:
        return self.page.locator("#currentAddress")

    @property
    def permanent_address(self) -> Locator:
        return self.page.locator("#permanentAddress")

    @property
    def submit_button(self) -> Locator:
        return self.page.get_by_role("button", name="Submit")

    @property
    def output(self) -> Locator:
        return self.page.locator("#output")

    @property
    def output_name(self) -> Locator:
        return self.output.locator("#name")

    @property
    def output_email(self) -> Locator:
        return self.output.locator("#email")

    @property
    def output_current_address(self) -> Locator:
        return self.output.locator("#currentAddress")

    @property
    def output_permanent_address(self) -> Locator:
        return self.output.locator("#permanentAddress")

    def fill_form(self, name: str, email: str, current_address: str, permanent_address: str) -> Self:
        self.full_name.fill(name)
        self.email.fill(email)
        self.current_address.fill(current_address)
        self.permanent_address.fill(permanent_address)
        return self

    def submit(self) -> Self:
        self.submit_button.click()
        return self
