"""Defects of demoqa.com that the suite keeps an eye on. The full list with steps is in docs/KNOWN_DEFECTS.md.

Every test describes the correct behaviour and is a strict xfail: it goes red the day the site is fixed. The marker is
applied right before the check of the defect, so a failure in the steps that lead to it is a real failure.
"""

from typing import Any

import allure
import pytest
from playwright.sync_api import BrowserContext, Page, expect

from api.bookstore_client import BookStoreClient
from api.models import Book, BookList, UserProfile
from pages.base_page import BasePage
from pages.book_store.profile_page import ProfilePage
from pages.elements.web_tables_page import WebTablesPage
from pages.forms.practice_form_page import PracticeFormPage

pytestmark = [allure.feature("Known defects"), pytest.mark.regression]

# The defects are stable states, not slow ones: there is no point in waiting for the full expect timeout.
DEFECT_TIMEOUT_MS = 3000


def expect_defect(request: pytest.FixtureRequest, number: str, reason: str) -> None:
    """From here on the test is expected to fail with an AssertionError because of the given defect."""
    request.applymarker(
        pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"demoqa defect {number}: {reason}")
    )


@allure.story("Web Tables")
def test_deleted_records_stay_deleted(page: Page, request: pytest.FixtureRequest) -> None:
    table = WebTablesPage(page).open()
    table.delete("cierra@example.com")
    expect(table.row("cierra@example.com")).to_have_count(0)

    table.delete("alden@example.com")
    expect(table.row("alden@example.com")).to_have_count(0)

    expect_defect(request, "D1", "deleting a record brings back the records deleted before it")
    expect(table.row("cierra@example.com")).to_have_count(0, timeout=DEFECT_TIMEOUT_MS)


@allure.story("Practice Form")
def test_result_window_closes(page: Page, request: pytest.FixtureRequest) -> None:
    form = PracticeFormPage(page).open()
    form.fill_required("Ann", "Lee", "Female", "1234567890").submit()
    expect(form.result_modal).to_be_visible()

    form.close_result_button.click()

    expect_defect(request, "D2", "the Close button of the result window does nothing")
    expect(form.result_modal).to_have_count(0, timeout=DEFECT_TIMEOUT_MS)


@allure.story("Practice Form")
def test_changing_the_state_resets_the_city(page: Page, request: pytest.FixtureRequest) -> None:
    form = PracticeFormPage(page).open()
    form.select_state_and_city("NCR", "Delhi")
    expect(form.chosen_city).to_have_text("Delhi")

    form.select_state("Haryana")
    expect(form.page.locator("#state")).to_contain_text("Haryana")

    expect_defect(request, "D7", "the city of the previous state stays chosen, the form accepts «Haryana Delhi»")
    expect(form.chosen_city).to_have_count(0, timeout=DEFECT_TIMEOUT_MS)


@allure.story("Profile")
def test_delete_all_books_empties_the_table(
    page: Page,
    logged_in_context: BrowserContext,
    api_user: dict[str, Any],
    bookstore: BookStoreClient,
    catalog: BookList,
    request: pytest.FixtureRequest,
) -> None:
    added = bookstore.add_books(api_user["user_id"], api_user["token"], [book.isbn for book in catalog.books[:2]])
    assert added.status == 201, f"POST /Books: {added.status} {added.text()}"
    profile = ProfilePage(page).open()
    expect(profile.book_rows).to_have_count(2)

    deletion = profile.confirm("Delete All Books")

    assert deletion.status == 204, f"DELETE /Books: {deletion.status}"
    state = UserProfile.model_validate(bookstore.get_user(api_user["user_id"], api_user["token"]).json())
    assert state.books == [], f"Books left on the backend: {state.books}"
    expect_defect(request, "D3", "the books are deleted on the backend but stay in the table until a reload")
    expect(profile.book_rows).to_have_count(0, timeout=DEFECT_TIMEOUT_MS)


@allure.story("Profile")
def test_deleting_the_account_logs_the_user_out(
    page: Page,
    logged_in_context: BrowserContext,
    api_user: dict[str, Any],
    bookstore: BookStoreClient,
    book: Book,
    request: pytest.FixtureRequest,
) -> None:
    # The book is a sign that the profile has loaded: until then the page re-renders and closes the confirmation.
    added = bookstore.add_books(api_user["user_id"], api_user["token"], [book.isbn])
    assert added.status == 201, f"POST /Books: {added.status} {added.text()}"
    profile = ProfilePage(page).open()
    expect(profile.book_rows).to_have_count(1)
    expect(profile.user_name).to_have_text(api_user["username"])

    deletion = profile.confirm("Delete Account")

    assert deletion.status == 204, f"DELETE /User: {deletion.status}"
    status = bookstore.get_user(api_user["user_id"], api_user["token"]).status
    assert status == 401, f"The account still answers after deletion: {status}"
    expect_defect(request, "D4", "the account is deleted but the page still shows its profile and keeps the session")
    expect(profile.user_name).to_be_hidden(timeout=DEFECT_TIMEOUT_MS)


@allure.story("Navigation")
def test_unknown_address_shows_a_page(page: Page, request: pytest.FixtureRequest) -> None:
    # `navigate`, not `open`: the blank page is the behaviour under test, not a site outage.
    unknown = BasePage(page)
    with page.expect_event("pageerror") as error:
        unknown.navigate("/no-such-page")
    assert "displayName" in error.value.message, f"Another error broke the page: {error.value.message}"

    expect_defect(request, "D11", "an unknown address gives a blank page instead of «not found»")
    expect(page.get_by_role("banner")).to_be_visible(timeout=DEFECT_TIMEOUT_MS)
