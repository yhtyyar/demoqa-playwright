"""Tests of the Forms section: Practice Form."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from config.test_data import TestData
from pages.forms.practice_form_page import PracticeFormPage

pytestmark = [allure.feature("Forms"), allure.story("Practice Form")]


class TestPracticeForm:
    @pytest.mark.smoke
    def test_submit_shows_entered_data(self, page: Page) -> None:
        """Required fields plus email and address: all values appear in the result window."""
        form = PracticeFormPage(page).open()
        data = TestData.practice_form()

        form.fill_required(data["first_name"], data["last_name"], "Male", data["mobile"])
        form.email.fill(data["email"])
        form.address.fill(data["address"])
        form.submit()

        expect(form.result_modal).to_be_visible()
        expect(form.result_value("Student Name")).to_have_text(f"{data['first_name']} {data['last_name']}")
        expect(form.result_value("Student Email")).to_have_text(data["email"])
        expect(form.result_value("Gender")).to_have_text("Male")
        expect(form.result_value("Mobile")).to_have_text(data["mobile"])
        expect(form.result_value("Address")).to_have_text(data["address"])

    @pytest.mark.regression
    @pytest.mark.parametrize("gender", ["Male", "Female", "Other"])
    def test_selected_gender_is_shown(self, page: Page, gender: str) -> None:
        form = PracticeFormPage(page).open()
        data = TestData.practice_form()

        form.fill_required(data["first_name"], data["last_name"], gender, data["mobile"]).submit()

        expect(form.result_value("Gender")).to_have_text(gender)

    @pytest.mark.regression
    def test_empty_form_is_not_submitted(self, page: Page) -> None:
        form = PracticeFormPage(page).open()

        form.submit()

        expect(form.result_modal).to_have_count(0)
        expect(form.form).to_have_class(re.compile(r"\bwas-validated\b"))
        for required in (form.first_name, form.last_name, form.mobile):
            expect(required).to_have_css("border-color", "rgb(220, 53, 69)")

    @pytest.mark.ui
    def test_main_fields_are_visible(self, page: Page) -> None:
        form = PracticeFormPage(page).open()

        for field in (form.first_name, form.last_name, form.email, form.mobile, form.address, form.submit_button):
            expect(field).to_be_visible()
        for option in ("Male", "Female", "Other"):
            expect(form.page.get_by_text(option, exact=True)).to_be_visible()
