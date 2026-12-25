"""Tests of the Elements section: Links, Broken Links and Images, Upload and Download, Dynamic Properties."""

import re
from pathlib import Path

import allure
import pytest
from playwright.sync_api import Page, expect

from config.settings import Settings
from pages.elements.broken_links_page import (
    BROKEN_LINK_URL,
    VALID_IMAGE_SRC,
    VALID_LINK_URL,
    BrokenLinksPage,
)
from pages.elements.dynamic_properties_page import DELAY_TIMEOUT_MS, DynamicPropertiesPage
from pages.elements.links_page import LinksPage
from pages.elements.upload_download_page import UploadDownloadPage

pytestmark = allure.feature("Elements")


@allure.story("Links")
class TestLinks:
    @pytest.mark.smoke
    def test_home_link_opens_new_tab(self, page: Page) -> None:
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
        """The real HTTP status of the response matches what the page shows the user."""
        links = LinksPage(page).open()

        response = links.click_api_link(link_id)

        assert response.status == status, f"{link_id}: expected HTTP {status}, got {response.status}"
        expect(links.response_message).to_contain_text(f"{status} and status text {status_text}")


@allure.story("Broken Links - Images")
class TestBrokenLinks:
    """Link targets are checked through the request context: a click on an external link leaves the site."""

    @pytest.mark.regression
    def test_valid_link_responds_ok(self, page: Page) -> None:
        broken = BrokenLinksPage(page).open()
        expect(broken.valid_link).to_have_attribute("href", VALID_LINK_URL)

        response = page.request.get(VALID_LINK_URL)

        assert response.status == 200, f"{VALID_LINK_URL}: expected HTTP 200, got {response.status}"

    @pytest.mark.regression
    def test_broken_link_responds_with_server_error(self, page: Page) -> None:
        """The target is an external service (the-internet.herokuapp.com) that always answers 500."""
        broken = BrokenLinksPage(page).open()
        expect(broken.broken_link).to_have_attribute("href", BROKEN_LINK_URL)

        response = page.request.get(BROKEN_LINK_URL)

        assert response.status == 500, f"{BROKEN_LINK_URL}: expected HTTP 500, got {response.status}"

    @pytest.mark.regression
    def test_broken_image_is_not_rendered(self, page: Page) -> None:
        broken = BrokenLinksPage(page).open()

        # naturalWidth is 0 for every image that has not loaded yet: `complete` makes the check meaningful.
        expect(broken.broken_image).to_have_js_property("complete", True)
        expect(broken.broken_image).to_have_js_property("naturalWidth", 0)

    @pytest.mark.regression
    def test_valid_image_is_served_as_an_image(self, page: Page, request: pytest.FixtureRequest) -> None:
        broken = BrokenLinksPage(page).open()
        expect(broken.valid_image).to_have_attribute("src", VALID_IMAGE_SRC)

        response = page.request.get(f"{Settings.BASE_URL}{VALID_IMAGE_SRC}")

        assert response.ok, f"{VALID_IMAGE_SRC}: HTTP {response.status}"
        content_type = response.headers["content-type"]
        # Marked here and not on the function: a missing image or an HTTP error is not the known defect.
        request.applymarker(
            pytest.mark.xfail(
                strict=True,
                raises=AssertionError,
                reason="demoqa defect: the 'valid' image /images/Toolsqa.jpg is answered with the HTML of the app "
                "(HTTP 200, text/html), so it is as broken as the one next to it",
            )
        )
        assert content_type.startswith("image/"), f"{VALID_IMAGE_SRC}: content type {content_type}"


@allure.story("Upload and Download")
class TestUploadDownload:
    @pytest.mark.smoke
    def test_download_file(self, page: Page, tmp_path: Path) -> None:
        upload_download = UploadDownloadPage(page).open()
        linked = upload_download.linked_file()

        download = upload_download.download()
        saved = tmp_path / download.suggested_filename
        download.save_as(saved)
        content = saved.read_bytes()

        assert download.suggested_filename == "sampleFile.jpeg", f"File name: {download.suggested_filename}"
        assert content.startswith(b"\xff\xd8\xff"), f"Not a JPEG: {len(content)} bytes, {content[:16]!r}"
        assert content.endswith(b"\xff\xd9"), f"The JPEG is cut off: {len(content)} bytes"
        assert content == linked, f"Saved {len(content)} bytes differ from the {len(linked)} bytes of the link"

    @pytest.mark.smoke
    @pytest.mark.parametrize("suffix", [".txt", ".csv"])
    def test_upload_file_shows_its_name(self, page: Page, tmp_path: Path, suffix: str) -> None:
        upload_download = UploadDownloadPage(page).open()
        file = tmp_path / f"upload{suffix}"
        file.write_text("id,name\n1,John\n")

        upload_download.upload(file)

        expect(upload_download.upload_result).to_have_text(f"C:\\fakepath\\{file.name}")


@allure.story("Dynamic Properties")
class TestDynamicProperties:
    """Element properties change after 5 s: wait through `expect` with headroom, no sleep."""

    @pytest.mark.smoke
    def test_enable_after_button_is_initially_disabled(self, page: Page) -> None:
        dynamic = DynamicPropertiesPage(page).open()

        expect(dynamic.enable_after_button).to_be_disabled()

    @pytest.mark.regression
    @pytest.mark.slow
    def test_enable_after_button_becomes_enabled(self, page: Page) -> None:
        dynamic = DynamicPropertiesPage(page).open()

        expect(dynamic.enable_after_button).to_be_enabled(timeout=DELAY_TIMEOUT_MS)

    @pytest.mark.regression
    @pytest.mark.slow
    def test_visible_after_button_appears(self, page: Page) -> None:
        """The button is absent from the DOM, and appears after 5 s."""
        dynamic = DynamicPropertiesPage(page).open()

        expect(dynamic.visible_after_button).to_have_count(0)
        expect(dynamic.visible_after_button).to_be_visible(timeout=DELAY_TIMEOUT_MS)

    @pytest.mark.regression
    @pytest.mark.slow
    def test_color_change_button_becomes_danger(self, page: Page) -> None:
        dynamic = DynamicPropertiesPage(page).open()

        expect(dynamic.color_change_button).not_to_have_class(re.compile(r"\btext-danger\b"))
        expect(dynamic.color_change_button).to_have_class(re.compile(r"\btext-danger\b"), timeout=DELAY_TIMEOUT_MS)
