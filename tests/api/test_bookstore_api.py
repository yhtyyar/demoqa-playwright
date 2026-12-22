"""API-тесты demoqa Book Store: контракт (pydantic), статусы, коды ошибок."""

from typing import Any

import allure
import pytest
from playwright.sync_api import APIResponse
from playwright.sync_api import Error as PlaywrightError

from api.bookstore_client import BookStoreClient
from api.models import ApiError, Book, BookList, CreatedUser, Token, UserProfile
from config.test_data import TestData
from utils.logger import logger

pytestmark = [pytest.mark.api, allure.feature("Book Store API")]


@pytest.fixture(scope="module")
def catalog(bookstore: BookStoreClient) -> BookList:
    resp = bookstore.get_books()
    assert resp.status == 200, f"GET /Books: {resp.status} {resp.text()}"
    return BookList.model_validate(resp.json())


def assert_error(resp: APIResponse, status: int, code: str) -> ApiError:
    assert resp.status == status, f"Ожидался HTTP {status}, получен {resp.status}: {resp.text()}"
    error = ApiError.model_validate(resp.json())
    assert error.code == code, f"Ожидался код ошибки {code}, получен {error.code}: {error.message}"
    return error


@allure.story("Каталог")
class TestCatalog:
    @pytest.mark.smoke
    def test_books_list_matches_schema(self, catalog: BookList) -> None:
        isbns = [b.isbn for b in catalog.books]
        assert isbns, "Каталог пуст"
        assert len(isbns) == len(set(isbns)), f"В каталоге повторяются ISBN: {isbns}"

    def test_get_book_by_isbn_matches_catalog(self, bookstore: BookStoreClient, catalog: BookList) -> None:
        expected = catalog.books[0]
        resp = bookstore.get_book(expected.isbn)
        assert resp.status == 200, f"GET /Book?ISBN={expected.isbn}: {resp.status} {resp.text()}"
        assert Book.model_validate(resp.json()) == expected, "Книга по ISBN не совпадает с записью в каталоге"

    def test_get_unknown_isbn_returns_error(self, bookstore: BookStoreClient) -> None:
        assert_error(bookstore.get_book("0000000000000"), 400, "1205")


@allure.story("Аккаунт")
class TestAccount:
    @pytest.mark.smoke
    def test_created_user_has_empty_profile(self, bookstore: BookStoreClient, api_user: dict[str, Any]) -> None:
        resp = bookstore.get_user(api_user["user_id"], api_user["token"])
        assert resp.status == 200, f"GET /User: {resp.status} {resp.text()}"
        profile = UserProfile.model_validate(resp.json())
        assert profile.username == api_user["username"], f"Чужой профиль: {profile.username}"
        assert profile.books == [], f"У нового пользователя есть книги: {profile.books}"

    def test_create_user_returns_contract(self, bookstore: BookStoreClient) -> None:
        creds = TestData.bookstore_credentials()
        resp = bookstore.create_user(creds["username"], creds["password"])
        assert resp.status == 201, f"POST /User: {resp.status} {resp.text()}"
        # Сначала убрать за собой, потом проверять контракт: падение схемы не оставит мусор.
        # Сбой уборки (сеть) не должен валить тест: контракт уже получен.
        try:
            token = bookstore.generate_token(creds["username"], creds["password"]).json()["token"]
            bookstore.delete_user(resp.json()["userID"], token)
        except PlaywrightError as exc:
            logger.warning("Пользователь %s не удалён: %s", creds["username"], exc)
        user = CreatedUser.model_validate(resp.json())
        assert user.username == creds["username"], f"username в ответе: {user.username}"

    @pytest.mark.parametrize(
        "password",
        ["Aa1!", "Password!", "Passw0rdX", "passw0rd!", "PASSW0RD!"],
        ids=["too_short", "no_digit", "no_special_char", "no_uppercase", "no_lowercase"],
    )
    def test_weak_password_is_rejected(self, bookstore: BookStoreClient, password: str) -> None:
        username = TestData.bookstore_credentials()["username"]
        assert_error(bookstore.create_user(username, password), 400, "1300")

    def test_empty_credentials_are_rejected(self, bookstore: BookStoreClient) -> None:
        assert_error(bookstore.create_user("", ""), 400, "1200")

    def test_duplicate_user_is_rejected(self, bookstore: BookStoreClient, api_user: dict[str, Any]) -> None:
        assert_error(bookstore.create_user(api_user["username"], api_user["password"]), 406, "1204")

    def test_token_not_issued_for_wrong_password(self, bookstore: BookStoreClient, api_user: dict[str, Any]) -> None:
        resp = bookstore.generate_token(api_user["username"], "Wr0ng!pass")
        assert resp.status == 200, f"GenerateToken: {resp.status} {resp.text()}"
        token = Token.model_validate(resp.json())
        assert token.status == "Failed", f"Токен выдан по неверному паролю: {token}"
        assert token.token is None, f"Токен выдан по неверному паролю: {token}"

    def test_profile_requires_token(self, bookstore: BookStoreClient, api_user: dict[str, Any]) -> None:
        assert_error(bookstore.get_user(api_user["user_id"], token=None), 401, "1200")


@allure.story("Коллекция пользователя")
class TestCollection:
    def test_added_book_appears_in_profile(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        isbn = catalog.books[0].isbn
        resp = bookstore.add_books(api_user["user_id"], api_user["token"], [isbn])
        assert resp.status == 201, f"POST /Books: {resp.status} {resp.text()}"

        profile = UserProfile.model_validate(bookstore.get_user(api_user["user_id"], api_user["token"]).json())
        assert [b.isbn for b in profile.books] == [isbn], f"Коллекция после добавления: {profile.books}"

    def test_same_book_cannot_be_added_twice(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        isbn = catalog.books[0].isbn
        first = bookstore.add_books(api_user["user_id"], api_user["token"], [isbn])
        assert first.status == 201, f"Первое добавление: {first.status} {first.text()}"
        assert_error(bookstore.add_books(api_user["user_id"], api_user["token"], [isbn]), 400, "1210")
