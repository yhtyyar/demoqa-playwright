"""Upload and Download page."""

import base64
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

    def linked_file(self) -> bytes:
        """The content the page offers: the link is a `data:` URL that carries the whole file in base64."""
        href = self.download_button.get_attribute("href") or ""
        return base64.b64decode(href.partition(";base64,")[2])

    def download(self) -> Download:
        with self.page.expect_download() as download:
            self.download_button.click()
        return download.value

    def upload(self, file: Path) -> Self:
        self.upload_input.set_input_files(file)
        return self
