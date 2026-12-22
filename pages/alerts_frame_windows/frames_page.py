"""Frames and Nested Frames pages: iframes."""

from playwright.sync_api import FrameLocator, Locator

from pages.base_page import BasePage


class FramesPage(BasePage):
    """https://demoqa.com/frames — two independent iframes with the same heading."""

    path = "/frames"

    def heading(self, frame_id: str) -> Locator:
        """Heading inside the `frame1` or `frame2` iframe."""
        return self.page.frame_locator(f"#{frame_id}").locator("#sampleHeading")


class NestedFramesPage(BasePage):
    """https://demoqa.com/nestedframes — the parent iframe contains a child one."""

    path = "/nestedframes"

    @property
    def parent_frame(self) -> FrameLocator:
        return self.page.frame_locator("#frame1")

    @property
    def child_frame(self) -> FrameLocator:
        return self.parent_frame.frame_locator("iframe")
