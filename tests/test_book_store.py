"""Book Store: гибридные сценарии — данные готовятся через API, проверяются в UI и наоборот."""

from typing import Any

import allure
import pytest
from playwright.sync_api import BrowserContext, Page, expect

from api.bookstore_client import BookStoreClient
from api.models import Book, BookList, UserProfile
from config.settings import Settings
from pages.book_store.login_page import LoginPage
from pages.book_store.profile_page import ProfilePage

pytestmark = allure.feature("Book Store: API + UI")


@pytest.fixture
def book(bookstore: BookStoreClient) -> Book:
    resp = bookstore.get_books()
    assert resp.status == 200, f"GET /Books: {resp.status} {resp.text()}"
    return BookList.model_validate(resp.json()).books[0]


class TestBookStoreHybrid:
    @pytest.mark.smoke
    def test_login_form_opens_profile(self, page: Page, api_user: dict[str, Any]) -> None:
        """Единственный тест, который логинится через форму: остальные берут сессию из API."""
        LoginPage(page).open().login(api_user["username"], api_user["password"])

        expect(page).to_have_url(f"{Settings.BASE_URL}/profile")
        expect(ProfilePage(page).user_name).to_have_text(api_user["username"])

    @pytest.mark.regression
    def test_book_added_via_api_is_shown_in_profile(
        self,
        page: Page,
        logged_in_context: BrowserContext,
        api_user: dict[str, Any],
        bookstore: BookStoreClient,
        book: Book,
    ) -> None:
        with allure.step("Arrange: книга добавлена через API"):
            resp = bookstore.add_books(api_user["user_id"], api_user["token"], [book.isbn])
            assert resp.status == 201, f"POST /Books: {resp.status} {resp.text()}"

        profile = ProfilePage(page).open()

        expect(profile.user_name).to_have_text(api_user["username"])
        expect(profile.book_link(book.title)).to_be_visible()

    @pytest.mark.regression
    def test_book_deleted_in_ui_is_removed_from_api(
        self,
        page: Page,
        logged_in_context: BrowserContext,
        api_user: dict[str, Any],
        bookstore: BookStoreClient,
        book: Book,
    ) -> None:
        with allure.step("Arrange: книга добавлена через API"):
            resp = bookstore.add_books(api_user["user_id"], api_user["token"], [book.isbn])
            assert resp.status == 201, f"POST /Books: {resp.status} {resp.text()}"

        profile = ProfilePage(page).open().delete_book(book.isbn)
        expect(profile.book_link(book.title)).to_have_count(0)

        with allure.step("Assert: коллекция пуста на бэкенде"):
            state = UserProfile.model_validate(bookstore.get_user(api_user["user_id"], api_user["token"]).json())
            assert state.books == [], f"Книга осталась в коллекции после удаления в UI: {state.books}"
