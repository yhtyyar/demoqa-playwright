"""Страница Slider."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage


class SliderPage(BasePage):
    """https://demoqa.com/slider."""

    path = "/slider"

    @property
    def slider(self) -> Locator:
        return self.page.get_by_role("slider")

    @property
    def value_input(self) -> Locator:
        return self.page.locator("#sliderValue")

    def set_value(self, value: int) -> Self:
        self.slider.fill(str(value))
        return self
