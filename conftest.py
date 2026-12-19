"""Глобальные фикстуры pytest."""

import json
import re
from pathlib import Path

import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

from api.bookstore_client import BookStoreClient
from config.settings import Settings
from config.test_data import TestData
from pages.main_page import MainPage
from utils.logger import logger

# Сторонние рекламные и аналитические домены demoqa: баннеры перекрывают элементы
# и дают «element intercepts pointer events». Режем на уровне сети, до рендера.
AD_HOSTS = re.compile(
    r"https?://([^/]+\.)?(googlesyndication\.com|doubleclick\.net|googletagservices\.com|googletagmanager\.com"
    r"|google-analytics\.com|adtrafficquality\.google|adplus\.[a-z]+|amazon-adsystem\.com)/"
)


@pytest.fixture(scope="session")
def pw() -> Playwright:
    """Один экземпляр Playwright на сессию: общий для браузера и API-клиента."""
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(pw: Playwright):
    """Создать экземпляр браузера на всю тестовую сессию.

    Поддерживаемые движки (BROWSER):
        - chromium — Blink (Google Chrome, Яндекс Браузер, Edge)
        - firefox  — Gecko (Mozilla Firefox)
        - webkit   — WebKit (Safari)

    Дополнительно (BROWSER_CHANNEL):
        - chrome, msedge — запуск реального браузера вместо встроенного
    """
    browser_args = {
        "headless": Settings.HEADLESS,
        "slow_mo": 100 if not Settings.HEADLESS else 0,
    }

    if Settings.BROWSER_CHANNEL:
        browser_args["channel"] = Settings.BROWSER_CHANNEL

    if Settings.BROWSER == "firefox":
        browser_type = pw.firefox
    elif Settings.BROWSER == "webkit":
        browser_type = pw.webkit
    else:
        browser_type = pw.chromium

    logger.info(
        "Запуск браузера: engine=%s, channel=%s, headless=%s",
        Settings.BROWSER,
        Settings.BROWSER_CHANNEL or "default",
        Settings.HEADLESS,
    )

    browser = browser_type.launch(**browser_args)
    yield browser
    browser.close()


@pytest.fixture(scope="function")
def context(browser: Browser, request: pytest.FixtureRequest):
    """Контекст браузера на тест: реклама блокируется, трейс пишется и
    прикладывается к Allure только при падении."""
    context = browser.new_context(
        viewport={"width": 1920, "height": 1080},
        ignore_https_errors=True,
    )
    context.route(AD_HOSTS, lambda route: route.abort())
    context.tracing.start(screenshots=True, snapshots=True)
    yield context

    if _failed(request.node):
        trace_path = Settings.REPORTS_DIR / "traces" / f"{request.node.name}.zip"
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=trace_path)
        allure.attach.file(str(trace_path), name="trace (npx playwright show-trace)", extension="zip")
    else:
        context.tracing.stop()
    context.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext, request: pytest.FixtureRequest) -> Page:
    """Создать новую страницу для каждого теста."""
    page = context.new_page()
    page.set_default_timeout(Settings.TIMEOUT)
    page.set_default_navigation_timeout(Settings.PAGE_LOAD_TIMEOUT)
    yield page

    if Settings.SCREENSHOT_ON_FAIL and _failed(request.node):
        try:
            png = page.screenshot(path=str(Settings.SCREENSHOTS_DIR / f"{request.node.name}.png"))
            allure.attach(png, name="screenshot on failure", attachment_type=allure.attachment_type.PNG)
        except Exception as exc:  # страница могла уже упасть вместе с браузером
            logger.warning("Скриншот при падении не снят: %s", exc)
    page.close()


@pytest.fixture(scope="function")
def main_page(page: Page) -> MainPage:
    """Создать объект главной страницы и открыть её."""
    return MainPage(page).open()


# --- API ---


@pytest.fixture(scope="session")
def bookstore(pw: Playwright) -> BookStoreClient:
    """Клиент Book Store API. Браузер для API-тестов не запускается."""
    request = pw.request.new_context(base_url=Settings.BASE_URL, timeout=Settings.TIMEOUT)
    yield BookStoreClient(request)
    request.dispose()


@pytest.fixture
def api_user(bookstore: BookStoreClient) -> dict:
    """Пользователь, созданный через API, с токеном. Удаляется после теста."""
    creds = TestData.bookstore_credentials()
    with allure.step("Precondition: пользователь создан через API"):
        created = bookstore.create_user(creds["username"], creds["password"])
        assert created.status == 201, f"Пользователь не создан: {created.status} {created.text()}"
        token = bookstore.generate_token(creds["username"], creds["password"]).json()
        assert token["status"] == "Success", f"Токен не выдан: {token}"
    user = {**creds, "user_id": created.json()["userID"], "token": token["token"], "expires": token["expires"]}
    yield user

    with allure.step("Cleanup: пользователь удалён через API"):
        # Свежий токен: UI-логин в тесте выдаёт новый и делает старый недействительным
        token = bookstore.generate_token(user["username"], user["password"]).json()["token"]
        resp = bookstore.delete_user(user["user_id"], token)
        if resp.status != 204:
            logger.warning("Пользователь %s не удалён: %s %s", user["username"], resp.status, resp.text())


# --- Отчётность ---


def _failed(node: pytest.Item) -> bool:
    rep = getattr(node, "rep_call", None)
    return bool(rep and rep.failed)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Сохранить результат фазы теста в item.rep_<phase> для фикстур."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


def pytest_sessionfinish(session: pytest.Session) -> None:
    """Окружение и категории падений для Allure."""
    alluredir = session.config.getoption("allure_report_dir", None)
    if not alluredir:
        return
    out = Path(alluredir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "environment.properties").write_text(
        f"Browser={Settings.BROWSER}\nBase.URL={Settings.BASE_URL}\nHeadless={Settings.HEADLESS}\n",
        encoding="utf-8",
    )
    categories = [
        {
            "name": "Site unavailable / network",
            "messageRegex": r"(?s).*(net::ERR_|ECONNRESET|ETIMEDOUT|Timeout \d+ms exceeded|\b50[234]\b).*",
            "matchedStatuses": ["broken", "failed"],
        },
        {
            "name": "Contract (schema) violations",
            "traceRegex": r"(?s).*ValidationError.*",
            "matchedStatuses": ["failed", "broken"],
        },
        {"name": "Product defects", "matchedStatuses": ["failed"]},
        {"name": "Test defects", "matchedStatuses": ["broken"]},
    ]
    (out / "categories.json").write_text(json.dumps(categories, indent=2), encoding="utf-8")
