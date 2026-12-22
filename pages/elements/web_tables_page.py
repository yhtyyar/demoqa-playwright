"""Web Tables page: a table of records with search and an add form."""

from typing import Self

from playwright.sync_api import Locator, expect

from pages.base_page import BasePage


class WebTablesPage(BasePage):
    """https://demoqa.com/webtables."""

    path = "/webtables"

    def open(self) -> Self:
        super().open()
        expect(self.rows.first).to_be_visible()
        return self

    @property
    def add_button(self) -> Locator:
        return self.page.get_by_role("button", name="Add")

    @property
    def search_box(self) -> Locator:
        return self.page.get_by_placeholder("Type to search")

    @property
    def form(self) -> Locator:
        """Modal form for adding/editing a record."""
        return self.page.get_by_role("dialog")

    @property
    def rows(self) -> Locator:
        """Data rows (without the header)."""
        return self.page.locator("tbody tr")

    def row(self, text: str) -> Locator:
        """The row containing the text (for example, the record's email)."""
        return self.rows.filter(has_text=text)

    def add_record(self, first_name: str, last_name: str, email: str, age: str, salary: str, department: str) -> Self:
        self.add_button.click()
        self.form.get_by_placeholder("First Name").fill(first_name)
        self.form.get_by_placeholder("Last Name").fill(last_name)
        self.form.get_by_placeholder("name@example.com").fill(email)
        self.form.get_by_placeholder("Age").fill(age)
        self.form.get_by_placeholder("Salary").fill(salary)
        self.form.get_by_placeholder("Department").fill(department)
        self.form.get_by_role("button", name="Submit").click()
        expect(self.form).to_be_hidden()
        return self

    def edit_salary(self, row_text: str, salary: str) -> Self:
        self.row(row_text).get_by_title("Edit").click()
        self.form.get_by_placeholder("Salary").fill(salary)
        self.form.get_by_role("button", name="Submit").click()
        expect(self.form).to_be_hidden()
        return self

    def delete(self, row_text: str) -> Self:
        self.row(row_text).get_by_title("Delete").click()
        return self

    def search(self, query: str) -> Self:
        self.search_box.fill(query)
        return self
