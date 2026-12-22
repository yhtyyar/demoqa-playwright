"""Тесты раздела Widgets: Accordian, Date Picker, Slider."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from pages.widgets.accordion_page import SECTIONS, AccordionPage
from pages.widgets.date_picker_page import DatePickerPage
from pages.widgets.slider_page import SliderPage

pytestmark = allure.feature("Widgets")

SECTION_TEXT_START = ("Lorem Ipsum is simply", "Contrary to popular belief", "It is a long established fact")


@allure.story("Accordian")
class TestAccordion:
    @pytest.mark.smoke
    def test_first_section_is_open_by_default(self, page: Page) -> None:
        """TC-W01."""
        accordion = AccordionPage(page).open()

        expect(accordion.header(SECTIONS[0])).to_have_attribute("aria-expanded", "true")
        expect(accordion.body(SECTIONS[0])).to_be_visible()
        expect(accordion.body(SECTIONS[0])).to_contain_text(SECTION_TEXT_START[0])

    @pytest.mark.regression
    @pytest.mark.parametrize("index", [1, 2], ids=["section2", "section3"])
    def test_opening_section_closes_the_previous_one(self, page: Page, index: int) -> None:
        """TC-W03/W04: в аккордеоне открыта только одна секция."""
        accordion = AccordionPage(page).open()

        accordion.toggle(SECTIONS[index])

        expect(accordion.body(SECTIONS[index])).to_be_visible()
        expect(accordion.body(SECTIONS[index])).to_contain_text(SECTION_TEXT_START[index])
        expect(accordion.header(SECTIONS[index])).to_have_attribute("aria-expanded", "true")
        expect(accordion.body(SECTIONS[0])).to_be_hidden()
        expect(accordion.header(SECTIONS[0])).to_have_attribute("aria-expanded", "false")

    @pytest.mark.regression
    def test_open_section_closes_on_second_click(self, page: Page) -> None:
        accordion = AccordionPage(page).open()
        expect(accordion.body(SECTIONS[0])).to_be_visible()

        accordion.toggle(SECTIONS[0])

        expect(accordion.body(SECTIONS[0])).to_be_hidden()

        accordion.toggle(SECTIONS[0])

        expect(accordion.body(SECTIONS[0])).to_be_visible()


@allure.story("Date Picker")
class TestDatePicker:
    @pytest.mark.smoke
    def test_inputs_are_visible(self, page: Page) -> None:
        """TC-DP01."""
        date_picker = DatePickerPage(page).open()

        expect(date_picker.date_input).to_be_visible()
        expect(date_picker.datetime_input).to_be_visible()

    @pytest.mark.regression
    def test_set_date_by_typing(self, page: Page) -> None:
        """TC-DP02."""
        date_picker = DatePickerPage(page).open()

        date_picker.set_date("05/15/2025")

        expect(date_picker.date_input).to_have_value("05/15/2025")

    @pytest.mark.regression
    def test_date_defaults_to_today(self, page: Page) -> None:
        date_picker = DatePickerPage(page).open()

        expect(date_picker.date_input).to_have_value(re.compile(r"^\d{2}/\d{2}/\d{4}$"))
        date_picker.date_input.click()
        # «Сегодня» берём из календаря страницы, а не из часов теста: иначе тест врёт около полуночи.
        expect(date_picker.selected_today).to_be_visible()

    @pytest.mark.ui
    def test_datetime_defaults_to_today(self, page: Page) -> None:
        date_picker = DatePickerPage(page).open()

        expect(date_picker.datetime_input).to_have_value(
            re.compile(r"^[A-Z][a-z]+ \d{1,2}, \d{4} \d{1,2}:\d{2} (AM|PM)$")
        )
        date_picker.datetime_input.click()
        expect(date_picker.selected_today).to_be_visible()


@allure.story("Slider")
class TestSlider:
    @pytest.mark.smoke
    def test_slider_is_visible(self, page: Page) -> None:
        """TC-S01."""
        slider = SliderPage(page).open()

        expect(slider.slider).to_be_visible()

    @pytest.mark.regression
    @pytest.mark.parametrize("value", [0, 75, 100], ids=["min", "middle", "max"])
    def test_set_slider_value(self, page: Page, value: int) -> None:
        """TC-S02."""
        slider = SliderPage(page).open()

        slider.set_value(value)

        expect(slider.value_input).to_have_value(str(value))

    @pytest.mark.regression
    def test_slider_default_value(self, page: Page) -> None:
        slider = SliderPage(page).open()

        expect(slider.value_input).to_have_value("25")
