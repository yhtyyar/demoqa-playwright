"""Глобальные фикстуры pytest."""

import json
import platform
import re
from collections.abc import Iterator
from importlib.metadata import version
from pathlib import Path
from typing import Any

import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, expect, sync_playwright
from playwright.sync_api import Error as PlaywrightError

from api.bookstore_client import BookStoreClient
from config.settings import Settings
from config.test_data import TestData
from utils.logger import logger

# Сторонние рекламные и аналитические домены demoqa: баннеры перекрывают элементы
# и дают «element intercepts pointer events». Режем на уровне сети, до рендера.
AD_HOSTS = re.compile(
    r"https?://([^/]+\.)?(googlesyndication\.com|doubleclick\.net|googletagservices\.com|googletagmanager\.com"
    r"|google-analytics\.com|adtrafficquality\.google|adplus\.[a-z]+|amazon-adsystem\.com)/"
)

# Контейнеры рекламы и футер остаются в вёрстке даже при заблокированной сети и мешают кликам.
HIDE_PAGE_NOISE = """
document.addEventListener("DOMContentLoaded", () => {
    const style = document.createElement("style");
    style.textContent = "#fixedban, .fixedban, #adplus-anchor, footer { display: none !important; }";
    document.head.append(style);
});
"""


def pytest_configure(config: pytest.Config) -> None:
    Settings.validate()
    Settings.SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    expect.set_options(timeout=Settings.EXPECT_TIMEOUT)


@pytest.fixture(scope="session")
def pw() -> Iterator[Playwright]:
    """Один экземпляр Playwright на сессию: общий для браузера и API-клиента."""
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(pw: Playwright) -> Iterator[Browser]:
    """Браузер на всю сессию. Движок задаёт BROWSER (chromium | firefox | webkit),
    BROWSER_CHANNEL (chrome, msedge) запускает установленный в системе браузер.

    Свои фикстуры вместо pytest-playwright нужны ради env-конфигурации для Docker/CI
    и вложений Allure при падении (трейс, скриншот).
    """
    logger.info("Запуск браузера: %s, channel=%s", Settings.BROWSER, Settings.BROWSER_CHANNEL or "default")
    launched = getattr(pw, Settings.BROWSER).launch(
        headless=Settings.HEADLESS,
        slow_mo=0 if Settings.HEADLESS else 100,
        channel=Settings.BROWSER_CHANNEL or None,
    )
    yield launched
    launched.close()


@pytest.fixture
def context(browser: Browser, request: pytest.FixtureRequest) -> Iterator[BrowserContext]:
    """Контекст на тест: реклама блокируется, трейс прикладывается к Allure только при падении."""
    context = browser.new_context(viewport={"width": 1920, "height": 1080})
    context.route(AD_HOSTS, lambda route: route.abort())
    context.add_init_script(HIDE_PAGE_NOISE)
    context.tracing.start(screenshots=True, snapshots=True)
    yield context

    if _failed(request.node):
        trace_path = Settings.REPORTS_DIR / "traces" / f"{_safe_name(request.node.name)}.zip"
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=trace_path)
        allure.attach.file(str(trace_path), name="trace (npx playwright show-trace)", extension="zip")
    else:
        context.tracing.stop()
    context.close()


@pytest.fixture
def page(context: BrowserContext, request: pytest.FixtureRequest) -> Iterator[Page]:
    """Новая страница для каждого теста; скриншот при падении."""
    page = context.new_page()
    page.set_default_timeout(Settings.TIMEOUT)
    page.set_default_navigation_timeout(Settings.PAGE_LOAD_TIMEOUT)
    yield page

    if Settings.SCREENSHOT_ON_FAIL and _failed(request.node):
        try:
            png = page.screenshot(path=str(Settings.SCREENSHOTS_DIR / f"{_safe_name(request.node.name)}.png"))
            allure.attach(png, name="screenshot on failure", attachment_type=allure.attachment_type.PNG)
        except Exception as exc:  # страница могла упасть вместе с браузером
            logger.warning("Скриншот при падении не снят: %s", exc)
    page.close()


@pytest.fixture(autouse=True)
def _allure_browser(request: pytest.FixtureRequest) -> None:
    """Пометить UI-тест браузером: без этого результаты трёх движков имеют одинаковый
    historyId и в общем отчёте Allure схлопываются в один."""
    if "browser" in request.fixturenames:
        allure.dynamic.parameter("browser", Settings.BROWSER)
        allure.dynamic.parent_suite(Settings.BROWSER)
        allure.dynamic.tag(Settings.BROWSER)


# --- API ---


@pytest.fixture(scope="session")
def bookstore(pw: Playwright) -> Iterator[BookStoreClient]:
    """Клиент Book Store API. Браузер для API-тестов не запускается."""
    request = pw.request.new_context(base_url=Settings.BASE_URL, timeout=Settings.TIMEOUT)
    yield BookStoreClient(request)
    request.dispose()


@pytest.fixture
def api_user(bookstore: BookStoreClient) -> Iterator[dict[str, Any]]:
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
        # Свежий токен: UI-логин в тесте выдаёт новый и делает старый недействительным.
        # Сетевой сбой в teardown не должен превращать пройденный тест в error.
        try:
            fresh = bookstore.generate_token(user["username"], user["password"]).json().get("token")
            if not fresh:
                logger.warning("Пользователь %s не удалён: токен не выдан", user["username"])
                return
            resp = bookstore.delete_user(user["user_id"], fresh)
            if resp.status != 204:
                logger.warning("Пользователь %s не удалён: %s %s", user["username"], resp.status, resp.text())
        except PlaywrightError as exc:
            logger.warning("Пользователь %s не удалён: %s", user["username"], exc)


# --- Отчётность ---


def _failed(node: pytest.Item) -> bool:
    rep = getattr(node, "rep_call", None)
    return bool(rep and rep.failed)


def _safe_name(name: str) -> str:
    """Имя теста с параметрами (`test[min]`) пригодно как имя файла."""
    return re.sub(r"[^\w.-]+", "_", name)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]) -> Iterator[None]:
    """Сохранить результат фазы теста в item.rep_<phase> для фикстур."""
    outcome = yield
    report = outcome.get_result()  # type: ignore[attr-defined]
    setattr(item, f"rep_{report.when}", report)


def pytest_sessionfinish(session: pytest.Session) -> None:
    """Окружение и категории падений для Allure (один раз, не в воркерах xdist)."""
    alluredir = session.config.getoption("allure_report_dir", None)
    if not alluredir or hasattr(session.config, "workerinput"):
        return
    out = Path(alluredir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "environment.properties").write_text(
        f"Browser={Settings.BROWSER}\nBase.URL={Settings.BASE_URL}\nHeadless={Settings.HEADLESS}\n"
        f"Playwright={version('playwright')}\nPython={platform.python_version()}\nOS={platform.system()}\n",
        encoding="utf-8",
    )
    categories = [
        {
            "name": "Site unavailable / network",
            "messageRegex": r"(?s).*(net::ERR_|ECONNRESET|ETIMEDOUT|Page\.goto: Timeout|\b50[234]\b).*",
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
