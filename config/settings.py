"""Global project settings (from environment variables and .env)."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BROWSERS = ("chromium", "firefox", "webkit")


class Settings:
    """Test environment settings. Values are read once at import time."""

    BASE_URL: str = os.getenv("BASE_URL", "https://demoqa.com").rstrip("/")
    BROWSER: str = os.getenv("BROWSER", "chromium").lower()
    BROWSER_CHANNEL: str = os.getenv("BROWSER_CHANNEL", "")
    HEADLESS: bool = os.getenv("HEADLESS", "true").lower() == "true"
    TIMEOUT: int = int(os.getenv("TIMEOUT", "30000"))
    SCREENSHOT_ON_FAIL: bool = os.getenv("SCREENSHOT_ON_FAIL", "true").lower() == "true"

    # Paths
    ROOT_DIR: Path = Path(__file__).parent.parent
    REPORTS_DIR: Path = ROOT_DIR / "reports"
    SCREENSHOTS_DIR: Path = REPORTS_DIR / "screenshots"

    # Timeouts, ms (with headroom for Firefox/WebKit in CI)
    PAGE_LOAD_TIMEOUT: int = 60000
    EXPECT_TIMEOUT: int = 10000

    @classmethod
    def validate(cls) -> None:
        """Stop the run on an invalid configuration instead of silently replacing it."""
        if cls.BROWSER not in BROWSERS:
            raise ValueError(f"BROWSER={cls.BROWSER!r}: expected one of {BROWSERS}")
