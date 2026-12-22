"""Tests of the Widgets section: Accordian, Auto Complete, Date Picker, Menu, Progress Bar, Slider, Tabs, Tool Tips."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from pages.widgets.accordion_page import SECTIONS, AccordionPage
from pages.widgets.auto_complete_page import AutoCompletePage
from pages.widgets.date_picker_page import DatePickerPage
from pages.widgets.menu_page import MenuPage
from pages.widgets.progress_bar_page import FILL_TIMEOUT_MS, ProgressBarPage
from pages.widgets.slider_page import SliderPage
from pages.widgets.tabs_page import TabsPage
from pages.widgets.tool_tips_page import ToolTipsPage

pytestmark = allure.feature("Widgets")

SECTION_TEXT_START = ("Lorem Ipsum is simply", "Contrary to popular belief", "It is a long established fact")


@allure.story("Accordian")
class TestAccordion:
    @pytest.mark.smoke
    def test_first_section_is_open_by_default(self, page: Page) -> None:
        accordion = AccordionPage(page).open()

        expect(accordion.header(SECTIONS[0])).to_have_attribute("aria-expanded", "true")
        expect(accordion.body(SECTIONS[0])).to_be_visible()
        expect(accordion.body(SECTIONS[0])).to_contain_text(SECTION_TEXT_START[0])

    @pytest.mark.regression
    @pytest.mark.parametrize("index", [1, 2], ids=["section2", "section3"])
    def test_opening_section_closes_the_previous_one(self, page: Page, index: int) -> None:
        """Only one accordion section is open at a time."""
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
        date_picker = DatePickerPage(page).open()

        expect(date_picker.date_input).to_be_visible()
        expect(date_picker.datetime_input).to_be_visible()

    @pytest.mark.regression
    def test_set_date_by_typing(self, page: Page) -> None:
        date_picker = DatePickerPage(page).open()

        date_picker.set_date("05/15/2025")

        expect(date_picker.date_input).to_have_value("05/15/2025")

    @pytest.mark.regression
    def test_date_defaults_to_today(self, page: Page) -> None:
        date_picker = DatePickerPage(page).open()

        expect(date_picker.date_input).to_have_value(re.compile(r"^\d{2}/\d{2}/\d{4}$"))
        date_picker.date_input.click()
        # "Today" comes from the page calendar, not the test clock: otherwise the test lies around midnight.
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
        slider = SliderPage(page).open()

        expect(slider.slider).to_be_visible()

    @pytest.mark.regression
    @pytest.mark.parametrize("value", [0, 75, 100], ids=["min", "middle", "max"])
    def test_set_slider_value(self, page: Page, value: int) -> None:
        slider = SliderPage(page).open()

        slider.set_value(value)

        expect(slider.value_input).to_have_value(str(value))

    @pytest.mark.regression
    def test_slider_default_value(self, page: Page) -> None:
        slider = SliderPage(page).open()

        expect(slider.value_input).to_have_value("25")


@allure.story("Progress Bar")
class TestProgressBar:
    @pytest.mark.smoke
    def test_bar_starts_empty(self, page: Page) -> None:
        progress = ProgressBarPage(page).open()

        expect(progress.bar).to_have_attribute("aria-valuenow", "0")
        expect(progress.start_stop_button).to_have_text("Start")

    @pytest.mark.regression
    def test_stopped_bar_holds_its_value_and_start_resumes_it(self, page: Page) -> None:
        """The page clock is faked: run_for() jumps ahead without real waiting, so a held value proves the pause."""
        progress = ProgressBarPage(page).open()
        page.clock.install()

        progress.start_stop_button.click()
        # The interval is created by the click handler: advance the clock only after the page switched to "Stop".
        expect(progress.start_stop_button).to_have_text("Stop")
        page.clock.run_for(2000)
        expect(progress.bar).not_to_have_attribute("aria-valuenow", "0")
        progress.start_stop_button.click()
        paused_at = progress.bar.get_attribute("aria-valuenow")
        assert paused_at, "The bar has no value"

        page.clock.run_for(5000)

        expect(progress.start_stop_button).to_have_text("Start")
        expect(progress.bar).to_have_attribute("aria-valuenow", paused_at)

        progress.start_stop_button.click()
        expect(progress.start_stop_button).to_have_text("Stop")
        page.clock.run_for(2000)

        expect(progress.bar).not_to_have_attribute("aria-valuenow", paused_at)

    @pytest.mark.regression
    @pytest.mark.slow
    def test_bar_fills_to_one_hundred_percent_and_can_be_reset(self, page: Page) -> None:
        progress = ProgressBarPage(page).open()

        progress.start_stop_button.click()

        expect(progress.bar).to_have_attribute("aria-valuenow", "100", timeout=FILL_TIMEOUT_MS)
        expect(progress.bar).to_have_text("100%")

        progress.reset_button.click()

        expect(progress.bar).to_have_attribute("aria-valuenow", "0")
        expect(progress.start_stop_button).to_have_text("Start")


@allure.story("Tabs")
class TestTabs:
    @pytest.mark.regression
    @pytest.mark.parametrize(
        ("name", "text_start"),
        [("Origin", SECTION_TEXT_START[1]), ("Use", SECTION_TEXT_START[2])],
        ids=["origin", "use"],
    )
    def test_selecting_a_tab_shows_its_panel_only(self, page: Page, name: str, text_start: str) -> None:
        tabs = TabsPage(page).open()

        tabs.tab(name).click()

        expect(tabs.tab(name)).to_have_attribute("aria-selected", "true")
        expect(tabs.panel(name)).to_contain_text(text_start)
        expect(tabs.panel("What")).to_be_hidden()

    @pytest.mark.regression
    def test_what_tab_is_selected_by_default(self, page: Page) -> None:
        tabs = TabsPage(page).open()

        expect(tabs.panel("What")).to_contain_text(SECTION_TEXT_START[0])

    @pytest.mark.ui
    def test_more_tab_is_disabled(self, page: Page) -> None:
        tabs = TabsPage(page).open()

        expect(tabs.tab("More")).to_be_disabled()


@allure.story("Tool Tips")
class TestToolTips:
    @pytest.mark.regression
    def test_hover_over_button_shows_tooltip(self, page: Page) -> None:
        tool_tips = ToolTipsPage(page).open()

        tool_tips.button.hover()

        expect(tool_tips.tooltip).to_have_text("You hovered over the Button")

    @pytest.mark.regression
    def test_hover_over_field_shows_tooltip(self, page: Page) -> None:
        tool_tips = ToolTipsPage(page).open()

        tool_tips.text_field.hover()

        expect(tool_tips.tooltip).to_have_text("You hovered over the text field")

    @pytest.mark.regression
    def test_tooltip_disappears_when_the_pointer_leaves(self, page: Page) -> None:
        tool_tips = ToolTipsPage(page).open()
        tool_tips.button.hover()
        expect(tool_tips.tooltip).to_be_visible()

        page.mouse.move(0, 0)

        expect(tool_tips.tooltip).to_have_count(0)


@allure.story("Menu")
class TestMenu:
    @pytest.mark.regression
    def test_hover_opens_nested_submenus(self, page: Page) -> None:
        menu = MenuPage(page).open()
        expect(menu.item("SUB SUB LIST")).to_be_hidden()

        menu.item("Main Item 2").hover()
        expect(menu.item("SUB SUB LIST")).to_be_visible()
        expect(menu.item("Sub Sub Item 1")).to_be_hidden()

        menu.item("SUB SUB LIST").hover()

        expect(menu.item("Sub Sub Item 1")).to_be_visible()
        expect(menu.item("Sub Sub Item 2")).to_be_visible()


@allure.story("Auto Complete")
class TestAutoComplete:
    @pytest.mark.regression
    def test_multiple_input_collects_chosen_colours(self, page: Page) -> None:
        auto = AutoCompletePage(page).open()

        auto.multiple_input.fill("re")
        auto.suggestion("Red").click()
        auto.multiple_input.fill("bl")
        auto.suggestion("Blue").click()

        expect(auto.multiple_values).to_have_text(["Red", "Blue"])

    @pytest.mark.regression
    def test_chosen_colour_can_be_removed(self, page: Page) -> None:
        auto = AutoCompletePage(page).open()
        auto.multiple_input.fill("re")
        auto.suggestion("Red").click()
        expect(auto.multiple_values).to_have_text(["Red"])

        auto.remove_value("Red").click()

        expect(auto.multiple_values).to_have_count(0)

    @pytest.mark.regression
    def test_single_input_keeps_the_chosen_colour(self, page: Page) -> None:
        auto = AutoCompletePage(page).open()

        auto.single_input.fill("gr")
        auto.suggestion("Green").click()

        expect(auto.single_value).to_have_text("Green")

    @pytest.mark.regression
    def test_unknown_colour_has_no_suggestions(self, page: Page) -> None:
        auto = AutoCompletePage(page).open()

        auto.multiple_input.fill("re")
        expect(page.get_by_role("option")).to_have_text(["Red", "Green"])

        auto.multiple_input.fill("zzz")

        expect(page.get_by_role("option")).to_have_count(0)
