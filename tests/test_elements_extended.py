"""Тесты раздела Elements: Links, Upload and Download, Dynamic Properties."""

import re
from pathlib import Path

import allure
import pytest
from playwright.sync_api import Page, expect

from config.settings import Settings
from pages.elements.dynamic_properties_page import DELAY_TIMEOUT_MS, DynamicPropertiesPage
from pages.elements.links_page import LinksPage
from pages.elements.upload_download_page import UploadDownloadPage

pytestmark = allure.feature("Elements")


@allure.story("Links")
class TestLinks:
    @pytest.mark.smoke
    def test_home_link_opens_new_tab(self, page: Page) -> None:
        """TC-L01."""
        links = LinksPage(page).open()

        new_tab = links.open_home_in_new_tab()

        expect(new_tab).to_have_url(f"{Settings.BASE_URL}/")

    @pytest.mark.regression
    @pytest.mark.parametrize(
        ("link_id", "status", "status_text"),
        [
            ("created", 201, "Created"),
            ("no-content", 204, "No Content"),
            ("bad-request", 400, "Bad Request"),
            ("unauthorized", 401, "Unauthorized"),
            ("forbidden", 403, "Forbidden"),
            ("invalid-url", 404, "Not Found"),
        ],
    )
    def test_api_link_returns_expected_status(self, page: Page, link_id: str, status: int, status_text: str) -> None:
        """TC-L02..L07: реальный HTTP-статус ответа совпадает с тем, что страница показывает пользователю."""
        links = LinksPage(page).open()

        response = links.click_api_link(link_id)

        assert response.status == status, f"{link_id}: ожидался HTTP {status}, получен {response.status}"
        expect(links.response_message).to_contain_text(f"{status} and status text {status_text}")


@allure.story("Upload and Download")
class TestUploadDownload:
    @pytest.mark.smoke
    def test_download_file(self, page: Page, tmp_path: Path) -> None:
        """TC-UD01."""
        upload_download = UploadDownloadPage(page).open()

        download = upload_download.download()
        saved = tmp_path / download.suggested_filename
        download.save_as(saved)

        assert download.suggested_filename == "sampleFile.jpeg", f"Имя файла: {download.suggested_filename}"
        assert saved.stat().st_size > 0, "Скачанный файл пустой"

    @pytest.mark.smoke
    @pytest.mark.parametrize("suffix", [".txt", ".csv"])
    def test_upload_file_shows_its_name(self, page: Page, tmp_path: Path, suffix: str) -> None:
        """TC-UD02."""
        upload_download = UploadDownloadPage(page).open()
        file = tmp_path / f"upload{suffix}"
        file.write_text("id,name\n1,John\n")

        upload_download.upload(file)

        expect(upload_download.upload_result).to_have_text(f"C:\\fakepath\\{file.name}")


@allure.story("Dynamic Properties")
class TestDynamicProperties:
    """Свойства элементов меняются через 5 с: ждём через `expect` с запасом, без sleep."""

    @pytest.mark.smoke
    def test_enable_after_button_is_initially_disabled(self, page: Page) -> None:
        """TC-D01."""
        dynamic = DynamicPropertiesPage(page).open()

        expect(dynamic.enable_after_button).to_be_disabled()

    @pytest.mark.regression
    @pytest.mark.slow
    def test_enable_after_button_becomes_enabled(self, page: Page) -> None:
        """TC-D02."""
        dynamic = DynamicPropertiesPage(page).open()

        expect(dynamic.enable_after_button).to_be_enabled(timeout=DELAY_TIMEOUT_MS)

    @pytest.mark.regression
    @pytest.mark.slow
    def test_visible_after_button_appears(self, page: Page) -> None:
        """TC-D03/D04: кнопки нет в DOM, через 5 с она появляется."""
        dynamic = DynamicPropertiesPage(page).open()

        expect(dynamic.visible_after_button).to_have_count(0)
        expect(dynamic.visible_after_button).to_be_visible(timeout=DELAY_TIMEOUT_MS)

    @pytest.mark.regression
    @pytest.mark.slow
    def test_color_change_button_becomes_danger(self, page: Page) -> None:
        dynamic = DynamicPropertiesPage(page).open()

        expect(dynamic.color_change_button).not_to_have_class(re.compile(r"\btext-danger\b"))
        expect(dynamic.color_change_button).to_have_class(re.compile(r"\btext-danger\b"), timeout=DELAY_TIMEOUT_MS)
