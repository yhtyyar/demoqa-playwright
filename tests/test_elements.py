"""Tests of the Elements section: Text Box, Check Box, Radio Button, Buttons, Web Tables."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from config.test_data import TestData
from pages.elements.buttons_page import ButtonsPage
from pages.elements.check_box_page import CheckBoxPage
from pages.elements.radio_button_page import RadioButtonPage
from pages.elements.text_box_page import TextBoxPage
from pages.elements.web_tables_page import WebTablesPage

pytestmark = allure.feature("Elements")


@allure.story("Text Box")
class TestTextBox:
    @pytest.mark.smoke
    @allure.severity(allure.severity_level.CRITICAL)
    def test_submit_with_valid_data(self, page: Page) -> None:
        """Entered data is shown in the result block."""
        text_box = TextBoxPage(page).open()
        data = TestData.textbox()

        text_box.fill_form(data["full_name"], data["email"], data["current_address"], data["permanent_address"])
        text_box.submit()

        expect(text_box.output_name).to_have_text(f"Name:{data['full_name']}")
        expect(text_box.output_email).to_have_text(f"Email:{data['email']}")
        expect(text_box.output_current_address).to_contain_text(data["current_address"])
        expect(text_box.output_permanent_address).to_contain_text(data["permanent_address"])

    @pytest.mark.regression
    def test_submit_with_empty_fields_shows_no_result(self, page: Page) -> None:
        text_box = TextBoxPage(page).open()
        data = TestData.textbox()

        text_box.submit()

        expect(text_box.output).to_be_hidden()
        # Positive control: the same button does show a result, so the empty block is not a dead Submit.
        text_box.fill_form(data["full_name"], data["email"], data["current_address"], data["permanent_address"])
        text_box.submit()
        expect(text_box.output_name).to_have_text(f"Name:{data['full_name']}")

    @pytest.mark.regression
    def test_invalid_email_is_marked_and_not_submitted(self, page: Page) -> None:
        text_box = TextBoxPage(page).open()

        text_box.fill_form("Test User", "invalid-email", "Address 1", "Address 2").submit()

        expect(text_box.email).to_have_class(re.compile(r"\bfield-error\b"))
        expect(text_box.output).to_be_hidden()

    @pytest.mark.ui
    def test_all_fields_visible(self, page: Page) -> None:
        text_box = TextBoxPage(page).open()

        for field in (
            text_box.full_name,
            text_box.email,
            text_box.current_address,
            text_box.permanent_address,
            text_box.submit_button,
        ):
            expect(field).to_be_visible()


@allure.story("Check Box")
class TestCheckBox:
    @pytest.mark.regression
    def test_check_leaf_item(self, page: Page) -> None:
        """A checked item appears in the result."""
        check_box = CheckBoxPage(page).open().expand_all()

        check_box.check("Notes")

        expect(check_box.checkbox("Notes")).to_have_attribute("aria-checked", "true")
        expect(check_box.selected).to_have_text(["notes"])

    @pytest.mark.regression
    def test_check_parent_selects_children(self, page: Page) -> None:
        check_box = CheckBoxPage(page).open().expand_all()

        check_box.check("Desktop")

        expect(check_box.selected).to_have_text(["desktop", "notes", "commands"])

    @pytest.mark.ui
    def test_expand_and_collapse_tree(self, page: Page) -> None:
        check_box = CheckBoxPage(page).open()

        check_box.expand_all()
        expect(check_box.node("Notes")).to_be_visible()

        check_box.toggle("Home")
        expect(check_box.node("Notes")).to_be_hidden()


@allure.story("Radio Button")
class TestRadioButton:
    @pytest.mark.smoke
    @pytest.mark.parametrize("option", ["Yes", "Impressive"])
    def test_select_option_shows_result(self, page: Page, option: str) -> None:
        """The selected value is shown in the result."""
        radio = RadioButtonPage(page).open()

        radio.select(option)

        expect(radio.result).to_have_text(option)

    @pytest.mark.regression
    def test_no_option_is_disabled(self, page: Page) -> None:
        radio = RadioButtonPage(page).open()

        expect(radio.radio("No")).to_be_disabled()

    @pytest.mark.ui
    def test_all_options_visible(self, page: Page) -> None:
        radio = RadioButtonPage(page).open()

        for option in ("Yes", "Impressive", "No"):
            expect(radio.page.get_by_text(option, exact=True)).to_be_visible()


@allure.story("Buttons")
class TestButtons:
    @pytest.mark.smoke
    def test_single_click(self, page: Page) -> None:
        buttons = ButtonsPage(page).open()

        buttons.perform_click()

        expect(buttons.click_message).to_have_text(TestData.EXPECTED_MESSAGES["button_click"])

    @pytest.mark.smoke
    def test_double_click(self, page: Page) -> None:
        buttons = ButtonsPage(page).open()

        buttons.perform_double_click()

        expect(buttons.double_click_message).to_have_text(TestData.EXPECTED_MESSAGES["button_double_click"])

    @pytest.mark.regression
    def test_right_click(self, page: Page) -> None:
        buttons = ButtonsPage(page).open()

        buttons.perform_right_click()

        expect(buttons.right_click_message).to_have_text(TestData.EXPECTED_MESSAGES["button_right_click"])


@allure.story("Web Tables")
class TestWebTables:
    @pytest.mark.regression
    def test_add_new_record(self, page: Page) -> None:
        """A new record appears in the table with all the entered values."""
        table = WebTablesPage(page).open()
        data = TestData.webtable_record()

        table.add_record(**data)

        row = table.row(data["email"])
        expect(row.locator("td")).to_have_text(
            [data["first_name"], data["last_name"], data["age"], data["email"], data["salary"], data["department"], ""]
        )
        expect(table.rows).to_have_count(4)

    @pytest.mark.regression
    def test_search_finds_record(self, page: Page) -> None:
        table = WebTablesPage(page).open()

        table.search("Cierra")

        expect(table.rows).to_have_count(1)
        expect(table.rows.first).to_contain_text("Cierra")

    @pytest.mark.ui
    def test_table_has_default_records(self, page: Page) -> None:
        table = WebTablesPage(page).open()

        expect(table.rows).to_have_count(3)

    @pytest.mark.regression
    def test_delete_record(self, page: Page) -> None:
        """A deleted record disappears, the others stay."""
        table = WebTablesPage(page).open()

        table.delete("cierra@example.com")

        expect(table.row("cierra@example.com")).to_have_count(0)
        expect(table.rows).to_have_count(2)

    @pytest.mark.regression
    def test_edit_record(self, page: Page) -> None:
        """An edited salary is saved in the row."""
        table = WebTablesPage(page).open()

        table.edit_salary("cierra@example.com", "99999")

        expect(table.row("cierra@example.com").locator("td").nth(4)).to_have_text("99999")

    @pytest.mark.regression
    def test_clearing_search_restores_records(self, page: Page) -> None:
        table = WebTablesPage(page).open()

        table.search("XXXXXXXXXX_NOTEXIST")
        expect(table.rows).to_have_count(0)
        table.search("")

        expect(table.rows).to_have_count(3)
