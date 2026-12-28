"""Global pytest fixtures."""

import json
import platform
import re
from collections.abc import Iterator
from contextlib import contextmanager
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
from utils.redact import redact

# Third-party ad and analytics domains of demoqa: banners cover elements
# and cause "element intercepts pointer events". Blocked at the network level, before rendering.
AD_HOSTS = re.compile(
    r"https?://([^/]+\.)?(googlesyndication\.com|doubleclick\.net|googletagservices\.com|googletagmanager\.com"
    r"|google-analytics\.com|adtrafficquality\.google|adplus\.[a-z]+|amazon-adsystem\.com)/"
)

# Ad containers and the footer stay in the markup even with the network blocked and get in the way of clicks.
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


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Smoke tests are the critical path: show them as `critical` in Allure unless a test sets its own severity."""
    for item in items:
        has_severity = any(m.kwargs.get("label_type") == "severity" for m in item.iter_markers("allure_label"))
        if item.get_closest_marker("smoke") and not has_severity:
            item.add_marker(pytest.mark.allure_label("critical", label_type="severity"))


@pytest.fixture(scope="session")
def pw() -> Iterator[Playwright]:
    """One Playwright instance per session, shared by the browser and the API client."""
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(pw: Playwright) -> Iterator[Browser]:
    """Browser for the whole session. BROWSER selects the engine (chromium | firefox | webkit),
    BROWSER_CHANNEL (chrome, msedge) launches a browser installed in the system.

    Own fixtures instead of pytest-playwright are needed for env-based configuration in Docker/CI
    and Allure attachments on failure (trace, screenshot).
    """
    logger.info("Launching browser: %s, channel=%s", Settings.BROWSER, Settings.BROWSER_CHANNEL or "default")
    launched = getattr(pw, Settings.BROWSER).launch(
        headless=Settings.HEADLESS,
        slow_mo=0 if Settings.HEADLESS else 100,
        channel=Settings.BROWSER_CHANNEL or None,
    )
    yield launched
    launched.close()


@pytest.fixture
def context(browser: Browser, request: pytest.FixtureRequest) -> Iterator[BrowserContext]:
    """Per-test context: ads are blocked, the trace is attached to Allure only on failure.

    Tests that use the temporary API user run without a trace: a trace stores the typed password
    and the cookie with the session token, and must not leave the machine in a report.
    """
    context = browser.new_context(viewport={"width": 1920, "height": 1080})
    context.route(AD_HOSTS, lambda route: route.abort())
    context.add_init_script(HIDE_PAGE_NOISE)
    traced = "api_user" not in request.fixturenames
    if traced:
        context.tracing.start(screenshots=True, snapshots=True)
    yield context

    if traced and _failed(request.node):
        trace_path = Settings.REPORTS_DIR / "traces" / f"{_safe_name(request.node.name)}.zip"
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=trace_path)
        allure.attach.file(str(trace_path), name="trace (npx playwright show-trace)", extension="zip")
    elif traced:
        context.tracing.stop()
    context.close()


@pytest.fixture
def page(context: BrowserContext, request: pytest.FixtureRequest) -> Iterator[Page]:
    """A fresh page for every test; screenshot on failure."""
    page = context.new_page()
    page.set_default_timeout(Settings.TIMEOUT)
    page.set_default_navigation_timeout(Settings.PAGE_LOAD_TIMEOUT)
    yield page

    if Settings.SCREENSHOT_ON_FAIL and _failed(request.node):
        try:
            png = page.screenshot(path=str(Settings.SCREENSHOTS_DIR / f"{_safe_name(request.node.name)}.png"))
            allure.attach(png, name="screenshot on failure", attachment_type=allure.attachment_type.PNG)
        except Exception as exc:  # the page may have crashed together with the browser
            logger.warning("Failure screenshot not taken: %s", exc)
    page.close()


@pytest.fixture(autouse=True)
def _allure_browser(request: pytest.FixtureRequest) -> None:
    """Mark a UI test with its browser: without it, results of the three engines share one
    historyId and collapse into one in the combined Allure report."""
    if "browser" in request.fixturenames:
        allure.dynamic.parameter("browser", Settings.BROWSER)
        allure.dynamic.parent_suite(Settings.BROWSER)
        allure.dynamic.tag(Settings.BROWSER)


# --- API ---


@pytest.fixture(scope="session")
def bookstore(pw: Playwright) -> Iterator[BookStoreClient]:
    """Book Store API client. No browser is launched for API tests."""
    request = pw.request.new_context(base_url=Settings.BASE_URL, timeout=Settings.TIMEOUT)
    yield BookStoreClient(request)
    request.dispose()


@contextmanager
def _temporary_user(bookstore: BookStoreClient, issue_token: bool) -> Iterator[dict[str, Any]]:
    """Create a user through the API and delete it afterwards; optionally issue a token right away."""
    creds = TestData.bookstore_credentials()
    with allure.step("Precondition: user created via API"):
        created = bookstore.create_user(creds["username"], creds["password"])
        assert created.status == 201, f"User not created: {created.status} {created.text()}"
    user: dict[str, Any] = {**creds, "user_id": created.json()["userID"]}
    try:
        if issue_token:
            token = bookstore.generate_token(creds["username"], creds["password"]).json()
            assert token["status"] == "Success", f"Token not issued: {token}"
            user |= {"token": token["token"], "expires": token["expires"]}
        yield user
    finally:
        with allure.step("Cleanup: user deleted via API"):
            # Fresh token: a UI login in the test issues a new one and invalidates the old one.
            # A network failure in teardown must not turn a passed test into an error.
            try:
                fresh = bookstore.generate_token(user["username"], user["password"]).json().get("token")
                if not fresh:
                    logger.warning("User %s not deleted: token not issued", user["username"])
                else:
                    resp = bookstore.delete_user(user["user_id"], fresh)
                    if resp.status != 204:
                        logger.warning("User %s not deleted: %s %s", user["username"], resp.status, resp.text())
            except PlaywrightError as exc:
                logger.warning("User %s not deleted: %s", user["username"], exc)


@pytest.fixture
def registered_user(bookstore: BookStoreClient) -> Iterator[dict[str, Any]]:
    """A user created through the API, no token issued yet. Deleted after the test."""
    with _temporary_user(bookstore, issue_token=False) as user:
        yield user


@pytest.fixture
def api_user(bookstore: BookStoreClient) -> Iterator[dict[str, Any]]:
    """A user created through the API, with a token. Deleted after the test."""
    with _temporary_user(bookstore, issue_token=True) as user:
        yield user


@pytest.fixture
def other_api_user(bookstore: BookStoreClient) -> Iterator[dict[str, Any]]:
    """A second user with a token, for tests that touch someone else's data."""
    with _temporary_user(bookstore, issue_token=True) as user:
        yield user


# --- Reporting ---


def _failed(node: pytest.Item) -> bool:
    rep = getattr(node, "rep_call", None)
    return bool(rep and rep.failed)


def _safe_name(name: str) -> str:
    """A test name with parameters (`test[min]`) made usable as a file name."""
    return re.sub(r"[^\w.-]+", "_", name)


@pytest.hookimpl(wrapper=True)
def pytest_pyfunc_call(pyfuncitem: pytest.Function) -> Iterator[None]:
    """Mask the password and the token of a temporary user in the error of a failed test, before any report sees it."""
    try:
        return (yield)
    except Exception as error:
        names = ("api_user", "other_api_user", "registered_user")
        users: list[Any] = [pyfuncitem.funcargs[name] for name in names if name in pyfuncitem.funcargs]
        redact(error, [user[key] for user in users for key in ("password", "token") if key in user])
        raise


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]) -> Iterator[None]:
    """Store the result of each test phase in item.rep_<phase> for fixtures."""
    outcome = yield
    report = outcome.get_result()  # type: ignore[attr-defined]
    setattr(item, f"rep_{report.when}", report)


def pytest_sessionfinish(session: pytest.Session) -> None:
    """Environment and failure categories for Allure (once, not in xdist workers)."""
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
            # SiteUnavailableError and ApiRequestError wrap navigation failures, a blank page and API connection errors
            "messageRegex": r"(?s).*(SiteUnavailableError|ApiRequestError|net::ERR_|ECONNRESET|\b50[234]\b).*",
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
