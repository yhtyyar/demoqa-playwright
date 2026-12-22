"""Базовый класс Page Object."""

from typing import ClassVar, Self

from playwright.sync_api import Page

from config.settings import Settings
from utils.logger import logger


class BasePage:
    """Общая часть всех страниц: адрес и открытие.

    Действия и проверки делает сам тест через Locator и `expect` — это даёт
    автоожидание Playwright. Page Object хранит локаторы и сценарии страницы.
    """

    path: ClassVar[str]

    def __init__(self, page: Page) -> None:
        self.page = page

    def open(self) -> Self:
        """Открыть страницу; готовность каждая страница определяет своими локаторами."""
        url = f"{Settings.BASE_URL}{self.path}"
        logger.info("Открытие страницы: %s", url)
        self.page.goto(url, wait_until="domcontentloaded")
        return self
