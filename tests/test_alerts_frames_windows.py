"""Тесты раздела Alerts, Frame & Windows.

Показывают то, что есть в Playwright из коробки:
- диалоги alert/confirm/prompt (`page.once("dialog")` + `expect_event`);
- новые вкладки и окна (`context.expect_page()`);
- вложенные iframe (`frame_locator`);
- модальные окна Bootstrap.
"""

import allure
import pytest
from playwright.sync_api import Page, expect

from config.settings import Settings
from config.test_data import TestData
from pages.alerts_frame_windows.alerts_page import AlertsPage
from pages.alerts_frame_windows.browser_windows_page import BrowserWindowsPage
from pages.alerts_frame_windows.frames_page import FramesPage, NestedFramesPage
from pages.alerts_frame_windows.modal_dialogs_page import ModalDialogsPage

pytestmark = allure.feature("Alerts, Frame & Windows")

MESSAGES = TestData.EXPECTED_MESSAGES


@allure.story("Alerts")
class TestAlerts:
    @pytest.mark.smoke
    def test_simple_alert_message(self, page: Page) -> None:
        """TC-A01."""
        alerts = AlertsPage(page).open()

        assert alerts.accept_alert() == MESSAGES["alert"]

    @pytest.mark.regression
    @pytest.mark.parametrize(
        ("accept", "result"),
        [(True, MESSAGES["confirm_ok"]), (False, MESSAGES["confirm_cancel"])],
        ids=["ok", "cancel"],
    )
    def test_confirm_dialog(self, page: Page, accept: bool, result: str) -> None:
        """TC-A02/A03."""
        alerts = AlertsPage(page).open()

        assert alerts.answer_confirm(accept=accept) == MESSAGES["confirm"]

        expect(alerts.confirm_result).to_have_text(result)

    @pytest.mark.regression
    def test_prompt_dialog(self, page: Page) -> None:
        """TC-A04."""
        alerts = AlertsPage(page).open()

        assert alerts.answer_prompt("Playwright Test Input") == MESSAGES["prompt"]

        expect(alerts.prompt_result).to_have_text("You entered Playwright Test Input")

    @pytest.mark.regression
    @pytest.mark.slow
    def test_timer_alert_appears_after_delay(self, page: Page) -> None:
        """TC-A05."""
        alerts = AlertsPage(page).open()

        assert alerts.accept_timer_alert() == MESSAGES["timer_alert"]


@allure.story("Browser Windows")
class TestBrowserWindows:
    @pytest.mark.smoke
    @pytest.mark.parametrize("kind", ["tab", "window"])
    def test_new_page_has_sample_content(self, page: Page, kind: str) -> None:
        """TC-BW01/BW02: новая вкладка и окно открывают sample page, исходная страница остаётся на месте."""
        browser_windows = BrowserWindowsPage(page).open()

        popup = browser_windows.open_new_tab() if kind == "tab" else browser_windows.open_new_window()

        expect(popup.locator("#sampleHeading")).to_have_text(MESSAGES["sample_page"])
        expect(page).to_have_url(f"{Settings.BASE_URL}{BrowserWindowsPage.path}")


@allure.story("Frames")
class TestFrames:
    @pytest.mark.smoke
    @pytest.mark.parametrize("frame_id", ["frame1", "frame2"])
    def test_frame_heading(self, page: Page, frame_id: str) -> None:
        """TC-F01/F02."""
        frames = FramesPage(page).open()

        expect(frames.heading(frame_id)).to_have_text(MESSAGES["sample_page"])


@allure.story("Nested Frames")
class TestNestedFrames:
    @pytest.mark.smoke
    def test_parent_frame_content(self, page: Page) -> None:
        """TC-NF01."""
        nested = NestedFramesPage(page).open()

        expect(nested.parent_frame.locator("body")).to_contain_text("Parent frame")

    @pytest.mark.regression
    def test_child_frame_content(self, page: Page) -> None:
        """TC-NF02."""
        nested = NestedFramesPage(page).open()

        expect(nested.child_frame.locator("body")).to_have_text("Child Iframe")


@allure.story("Modal Dialogs")
class TestModalDialogs:
    @pytest.mark.smoke
    def test_small_modal_opens_and_closes(self, page: Page) -> None:
        """TC-MD01."""
        modal = ModalDialogsPage(page).open()

        modal.small_modal_button.click()
        expect(modal.title).to_have_text("Small Modal")
        expect(modal.body).to_have_text("This is a small modal. It has very less content")

        modal.close_button.click()
        expect(modal.modal).to_be_hidden()

    @pytest.mark.regression
    def test_large_modal_opens_and_closes(self, page: Page) -> None:
        """TC-MD02."""
        modal = ModalDialogsPage(page).open()

        modal.large_modal_button.click()
        expect(modal.title).to_have_text("Large Modal")
        expect(modal.body).to_contain_text("Lorem Ipsum is simply dummy text")

        modal.close_button.click()
        expect(modal.modal).to_be_hidden()
