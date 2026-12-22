"""Глобальные настройки проекта (из переменных окружения и .env)."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BROWSERS = ("chromium", "firefox", "webkit")


class Settings:
    """Настройки тестового окружения. Значения читаются один раз при импорте."""

    BASE_URL: str = os.getenv("BASE_URL", "https://demoqa.com").rstrip("/")
    BROWSER: str = os.getenv("BROWSER", "chromium").lower()
    BROWSER_CHANNEL: str = os.getenv("BROWSER_CHANNEL", "")
    HEADLESS: bool = os.getenv("HEADLESS", "true").lower() == "true"
    TIMEOUT: int = int(os.getenv("TIMEOUT", "30000"))
    SCREENSHOT_ON_FAIL: bool = os.getenv("SCREENSHOT_ON_FAIL", "true").lower() == "true"

    # Пути
    ROOT_DIR: Path = Path(__file__).parent.parent
    REPORTS_DIR: Path = ROOT_DIR / "reports"
    SCREENSHOTS_DIR: Path = REPORTS_DIR / "screenshots"

    # Таймауты, мс (с запасом для Firefox/WebKit в CI)
    PAGE_LOAD_TIMEOUT: int = 60000
    EXPECT_TIMEOUT: int = 10000

    @classmethod
    def validate(cls) -> None:
        """Остановить запуск на неверной конфигурации, а не молча подменять её."""
        if cls.BROWSER not in BROWSERS:
            raise ValueError(f"BROWSER={cls.BROWSER!r}: допустимо одно из {BROWSERS}")
