"""Practice Form page: a student registration form."""

import re
from datetime import date
from pathlib import Path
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

    @property
    def birth_date(self) -> Locator:
        return self.page.locator("#dateOfBirthInput")

    @property
    def subjects(self) -> Locator:
        return self.page.locator("#subjectsInput")

    @property
    def picture(self) -> Locator:
        return self.page.locator("#uploadPicture")

    @property
    def state(self) -> Locator:
        return self.page.locator("#state").get_by_role("combobox")

    @property
    def city(self) -> Locator:
        return self.page.locator("#city").get_by_role("combobox")

    @property
    def invalid_fields(self) -> Locator:
        """Fields the browser's constraint validation rejects: text inputs, textarea and radio buttons."""
        return self.form.locator("input:invalid, textarea:invalid")

    def gender(self, option: str) -> Locator:
        """Gender radio button: 'Male', 'Female' or 'Other'."""
        return self.page.get_by_role("radio", name=option, exact=True)

    @property
    def result_modal(self) -> Locator:
        """The «Thanks for submitting the form» window with the entered data."""
        return self.page.get_by_role("dialog")

    @property
    def close_result_button(self) -> Locator:
        return self.result_modal.get_by_role("button", name="Close", exact=True)

    @property
    def chosen_city(self) -> Locator:
        """The city shown in the closed dropdown; no element when nothing is chosen."""
        return self.page.locator("#city [class*='singleValue']")

    def select_state(self, state: str) -> Self:
        self.state.fill(state)
        self.page.get_by_role("option", name=state, exact=True).click()
        return self

    def result_value(self, label: str) -> Locator:
        """Value of a result row by its label: 'Student Name', 'Gender', 'Mobile', …"""
        row = self.result_modal.locator("tbody tr").filter(has=self.page.get_by_role("cell", name=label, exact=True))
        return row.locator("td").nth(1)

    def fill_required(self, first_name: str, last_name: str, gender: str, mobile: str) -> Self:
        """Fill in the required fields (first name, last name, gender, phone).

        An empty value leaves that field blank, which is how negative tests omit a required field.
        """
        self.first_name.fill(first_name)
        self.last_name.fill(last_name)
        if gender:
            self.gender(gender).check()
        self.mobile.fill(mobile)
        return self

    def hobby(self, name: str) -> Locator:
        return self.page.get_by_role("checkbox", name=name, exact=True)

    def pick_birth_date(self, day: date) -> Self:
        """Choose the date in the calendar widget through its month and year dropdowns."""
        self.birth_date.click()
        # The dropdowns are plain <select>s without an accessible name: only their class tells them apart.
        self.page.locator(".react-datepicker__month-select").select_option(label=day.strftime("%B"))
        self.page.locator(".react-datepicker__year-select").select_option(str(day.year))
        # Day cells are labelled 'Choose Monday, May 15th, 1995'; the ordinal suffix varies.
        label = re.compile(rf"Choose \w+, {day:%B} {day.day}(st|nd|rd|th), {day.year}")
        self.page.get_by_role("gridcell", name=label).click()
        return self

    def add_subject(self, subject: str) -> Self:
        """Type into the autocomplete and pick the suggestion."""
        self.subjects.fill(subject)
        self.page.get_by_role("option", name=subject, exact=True).click()
        return self

    def select_state_and_city(self, state: str, city: str) -> Self:
        """Pick the state first: the city list is disabled until then."""
        self.select_state(state)
        self.city.fill(city)
        self.page.get_by_role("option", name=city, exact=True).click()
        return self

    def upload_picture(self, file: Path) -> Self:
        self.picture.set_input_files(file)
        return self

    def submit(self) -> Self:
        self.submit_button.click()
        return self
