"""Date Picker page."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage


class DatePickerPage(BasePage):
    """https://demoqa.com/date-picker."""

    path = "/date-picker"

    @property
    def date_input(self) -> Locator:
        return self.page.locator("#datePickerMonthYearInput")

    @property
    def datetime_input(self) -> Locator:
        return self.page.locator("#dateAndTimePickerInput")

    @property
    def selected_today(self) -> Locator:
        """The day that is both selected and today in the open calendar."""
        return self.page.locator(".react-datepicker__day--selected.react-datepicker__day--today")

    def set_date(self, value: str) -> Self:
        """Type the date (`MM/DD/YYYY`) and confirm with Enter."""
        self.date_input.fill(value)
        self.date_input.press("Enter")
        return self
