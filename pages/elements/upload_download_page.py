"""Upload and Download page."""

from pathlib import Path
from typing import Self

from playwright.sync_api import Download, Locator

from pages.base_page import BasePage


class UploadDownloadPage(BasePage):
    """https://demoqa.com/upload-download."""

    path = "/upload-download"

    @property
    def download_button(self) -> Locator:
        return self.page.locator("#downloadButton")

    @property
    def upload_input(self) -> Locator:
        return self.page.locator("#uploadFile")

    @property
    def upload_result(self) -> Locator:
        """Path of the uploaded file (`C:\\fakepath\\<name>`)."""
        return self.page.locator("#uploadedFilePath")

    def download(self) -> Download:
        with self.page.expect_download() as download:
            self.download_button.click()
        return download.value

    def upload(self, file: Path) -> Self:
        self.upload_input.set_input_files(file)
        return self
