"""Accessibility of the key pages, checked with axe-core.

demoqa has known violations, so a test does not demand a clean page: it compares the critical and serious ones
with the reviewed baseline (`a11y_baseline.json`: rule id -> number of elements) and fails on any difference.
"""

import json
from collections.abc import Callable
from pathlib import Path

import allure
import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Locator, Page, expect

from config.settings import Settings
from pages.book_store.books_page import BooksPage
from pages.book_store.login_page import LoginPage
from pages.elements.text_box_page import TextBoxPage
from pages.elements.web_tables_page import WebTablesPage
from pages.forms.practice_form_page import PracticeFormPage
from utils.a11y import blocking_counts, diff_with_baseline

pytestmark = [
    pytest.mark.a11y,
    pytest.mark.skipif(Settings.BROWSER != "chromium", reason="the baseline is reviewed on Chromium only"),
    allure.feature("Accessibility"),
]

BASELINE: dict[str, dict[str, int]] = json.loads(
    Path(__file__).with_name("a11y_baseline.json").read_text(encoding="utf-8")
)

# Each entry opens a page and returns the element that proves its content is rendered: a scan of a half-rendered
# page would count fewer elements than the baseline.
PAGES: dict[str, Callable[[Page], Locator]] = {
    "practice_form": lambda page: PracticeFormPage(page).open().state,
    "text_box": lambda page: TextBoxPage(page).open().submit_button,
    "web_tables": lambda page: WebTablesPage(page).open().rows.first,
    "login": lambda page: LoginPage(page).open().login_button,
    "books": lambda page: BooksPage(page).open().titles.first,
}


@pytest.mark.parametrize("name", PAGES)
def test_no_new_serious_violations(page: Page, name: str) -> None:
    """Critical and serious violations match the baseline: nothing new, nothing silently fixed."""
    expect(PAGES[name](page)).to_be_visible()

    with allure.step("axe-core scan"):
        results = Axe().run(page, options=None)
    allure.attach(
        json.dumps(results.response, indent=2),
        name="axe report (full)",
        attachment_type=allure.attachment_type.JSON,
    )
    allure.attach(results.generate_report(), name="axe violations", attachment_type=allure.attachment_type.TEXT)

    actual = blocking_counts(results.response["violations"])
    problems = diff_with_baseline(actual, BASELINE[name])
    assert not problems, "\n".join([*problems, f"actual: {json.dumps(actual, sort_keys=True)}"])
