"""Страницы Frames и Nested Frames — iframe."""

from playwright.sync_api import FrameLocator, Locator

from pages.base_page import BasePage


class FramesPage(BasePage):
    """https://demoqa.com/frames — два независимых iframe с одинаковым заголовком."""

    path = "/frames"

    def heading(self, frame_id: str) -> Locator:
        """Заголовок внутри iframe `frame1` или `frame2`."""
        return self.page.frame_locator(f"#{frame_id}").locator("#sampleHeading")


class NestedFramesPage(BasePage):
    """https://demoqa.com/nestedframes — родительский iframe содержит дочерний."""

    path = "/nestedframes"

    @property
    def parent_frame(self) -> FrameLocator:
        return self.page.frame_locator("#frame1")

    @property
    def child_frame(self) -> FrameLocator:
        return self.parent_frame.frame_locator("iframe")
