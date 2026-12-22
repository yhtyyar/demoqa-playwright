"""Tests of the Forms section: Practice Form."""

import re
from pathlib import Path

import allure
import pytest
from playwright.sync_api import Page, expect

from config.test_data import TestData
from pages.forms.practice_form_page import PracticeFormPage

pytestmark = [allure.feature("Forms"), allure.story("Practice Form")]

# Set on the form when Submit is pressed, valid or not: proves the submit was processed before absence is asserted.
WAS_VALIDATED = re.compile(r"\bwas-validated\b")
VALID_REQUIRED = {"first_name": "Ann", "last_name": "Lee", "gender": "Male", "mobile": "1234567890"}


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
    def test_fully_filled_form_shows_every_field_in_result(self, page: Page, tmp_path: Path) -> None:
        """All fields, including date picker, autocomplete, state/city dropdowns and the picture upload."""
        form = PracticeFormPage(page).open()
        data = TestData.practice_form()
        picture = tmp_path / "avatar.png"
        picture.write_bytes(b"not a real image: the form only reports the file name")

        form.fill_required(data["first_name"], data["last_name"], data["gender"], data["mobile"])
        form.email.fill(data["email"])
        form.pick_birth_date(data["birth_date"])
        for subject in data["subjects"]:
            form.add_subject(subject)
        for hobby in data["hobbies"]:
            form.hobby(hobby).check()
        form.upload_picture(picture)
        form.address.fill(data["address"])
        form.select_state_and_city(data["state"], data["city"])
        form.submit()

        expect(form.result_modal).to_contain_text("Thanks for submitting the form")
        expect(form.result_value("Student Name")).to_have_text(f"{data['first_name']} {data['last_name']}")
        expect(form.result_value("Student Email")).to_have_text(data["email"])
        expect(form.result_value("Gender")).to_have_text(data["gender"])
        expect(form.result_value("Mobile")).to_have_text(data["mobile"])
        expect(form.result_value("Date of Birth")).to_have_text(f"{data['birth_date']:%d %B},{data['birth_date'].year}")
        expect(form.result_value("Subjects")).to_have_text(", ".join(data["subjects"]))
        expect(form.result_value("Hobbies")).to_have_text(", ".join(data["hobbies"]))
        expect(form.result_value("Picture")).to_have_text(picture.name)
        expect(form.result_value("Address")).to_have_text(data["address"])
        expect(form.result_value("State and City")).to_have_text(f"{data['state']} {data['city']}")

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
        expect(form.form).to_have_class(WAS_VALIDATED)
        for required in (form.first_name, form.last_name, form.mobile):
            expect(required).to_have_css("border-color", "rgb(220, 53, 69)")

    @pytest.mark.regression
    @pytest.mark.parametrize(
        ("blank", "invalid_count"),
        [("first_name", 1), ("last_name", 1), ("gender", 3), ("mobile", 1)],
        ids=["first_name", "last_name", "gender", "mobile"],
    )
    def test_form_without_a_required_field_is_not_submitted(self, page: Page, blank: str, invalid_count: int) -> None:
        """The three gender radio buttons are one required field: all of them are invalid when none is chosen."""
        form = PracticeFormPage(page).open()

        form.fill_required(**{**VALID_REQUIRED, blank: ""}).submit()

        expect(form.form).to_have_class(WAS_VALIDATED)
        expect(form.result_modal).to_have_count(0)
        expect(form.invalid_fields).to_have_count(invalid_count)

    @pytest.mark.regression
    @pytest.mark.parametrize("mobile", ["12345", "abcdefghij"], ids=["too_short", "not_digits"])
    def test_invalid_mobile_is_not_submitted(self, page: Page, mobile: str) -> None:
        form = PracticeFormPage(page).open()

        form.fill_required(**{**VALID_REQUIRED, "mobile": mobile}).submit()

        expect(form.form).to_have_class(WAS_VALIDATED)
        expect(form.result_modal).to_have_count(0)
        expect(form.invalid_fields).to_have_count(1)
        expect(form.mobile).to_have_css("border-color", "rgb(220, 53, 69)")

    @pytest.mark.regression
    def test_mobile_field_accepts_at_most_ten_characters(self, page: Page) -> None:
        form = PracticeFormPage(page).open()

        form.mobile.press_sequentially("123456789012345")

        expect(form.mobile).to_have_value("1234567890")

    @pytest.mark.regression
    def test_invalid_email_is_not_submitted(self, page: Page) -> None:
        form = PracticeFormPage(page).open()

        form.fill_required(**VALID_REQUIRED)
        form.email.fill("not-an-email")
        form.submit()

        expect(form.form).to_have_class(WAS_VALIDATED)
        expect(form.result_modal).to_have_count(0)
        expect(form.invalid_fields).to_have_count(1)

    @pytest.mark.ui
    def test_main_fields_are_visible(self, page: Page) -> None:
        form = PracticeFormPage(page).open()

        for field in (form.first_name, form.last_name, form.email, form.mobile, form.address, form.submit_button):
            expect(field).to_be_visible()
        for option in ("Male", "Female", "Other"):
            expect(form.page.get_by_text(option, exact=True)).to_be_visible()
