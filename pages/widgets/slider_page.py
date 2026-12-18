"""Страница Slider — ползунок диапазона."""

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class SliderPage(BasePage):
    """Page Object для страницы https://demoqa.com/slider."""

    # На DemoQA сам input имеет класс range-slider, а не контейнер вокруг него
    INPUT_SLIDER = "input.range-slider"
    INPUT_VALUE = "#sliderValue"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def open(self) -> "SliderPage":
        """Открыть страницу Slider."""
        super().open("/slider")
        return self

    @property
    def slider(self) -> Locator:
        """Ползунок range input."""
        return self.page.locator(self.INPUT_SLIDER)

    @property
    def value_input(self) -> Locator:
        """Поле отображения текущего значения."""
        return self.page.locator(self.INPUT_VALUE)

    def set_value(self, value: int) -> "SliderPage":
        """Установить значение ползунка через locator.fill().

        fill() корректно выставляет значение range-input и рассылает события
        так, что их видит React; ручной dispatchEvent React игнорирует
        (значение остаётся 25), а drag зависит от пикселей и масштаба.

        Args:
            value: Числовое значение от 0 до 100.

        Returns:
            Экземпляр SliderPage для chaining.
        """
        self.slider.fill(str(value))
        return self

    def get_value(self) -> int:
        """Получить текущее числовое значение из поля-индикатора.

        Returns:
            Числовое значение ползунка.
        """
        return int(self.value_input.input_value() or "0")
