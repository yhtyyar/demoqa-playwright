"""Practice Form page: a student registration form."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage


class PracticeFormPage(BasePage):
    """https://demoqa.com/automation-practice-form."""

    path = "/automation-practice-form"

    @property
    def form(self) -> Locator:
        return self.page.locator("#userForm")

    @property
    def first_name(self) -> Locator:
        return self.page.get_by_placeholder("First Name")

    @property
    def last_name(self) -> Locator:
        return self.page.get_by_placeholder("Last Name")

    @property
    def email(self) -> Locator:
        return self.page.get_by_placeholder("name@example.com")

    @property
    def mobile(self) -> Locator:
        return self.page.get_by_placeholder("Mobile Number")

    @property
    def address(self) -> Locator:
        return self.page.get_by_placeholder("Current Address")

    @property
    def submit_button(self) -> Locator:
        return self.page.get_by_role("button", name="Submit")

    def gender(self, option: str) -> Locator:
        """Gender radio button: 'Male', 'Female' or 'Other'."""
        return self.page.get_by_role("radio", name=option, exact=True)

    @property
    def result_modal(self) -> Locator:
        """The «Thanks for submitting the form» window with the entered data."""
        return self.page.get_by_role("dialog")

    def result_value(self, label: str) -> Locator:
        """Value of a result row by its label: 'Student Name', 'Gender', 'Mobile', …"""
        row = self.result_modal.locator("tbody tr").filter(has=self.page.get_by_role("cell", name=label, exact=True))
        return row.locator("td").nth(1)

    def fill_required(self, first_name: str, last_name: str, gender: str, mobile: str) -> Self:
        """Fill in the required fields (first name, last name, gender, phone)."""
        self.first_name.fill(first_name)
        self.last_name.fill(last_name)
        self.gender(gender).check()
        self.mobile.fill(mobile)
        return self

    def submit(self) -> Self:
        self.submit_button.click()
        return self
