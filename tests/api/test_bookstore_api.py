"""demoqa Book Store API tests: contract (pydantic), statuses, error codes."""

from collections.abc import Callable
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


def assert_error(resp: APIResponse, status: int, code: str) -> ApiError:
    assert resp.status == status, f"Expected HTTP {status}, got {resp.status}: {resp.text()}"
    error = ApiError.model_validate(resp.json())
    assert error.code == code, f"Expected error code {code}, got {error.code}: {error.message}"
    return error


@allure.story("Catalog")
class TestCatalog:
    @pytest.mark.smoke
    def test_books_list_matches_schema(self, catalog: BookList) -> None:
        isbns = [b.isbn for b in catalog.books]
        assert isbns, "The catalog is empty"
        assert len(isbns) == len(set(isbns)), f"Duplicate ISBNs in the catalog: {isbns}"

    def test_get_book_by_isbn_matches_catalog(self, bookstore: BookStoreClient, catalog: BookList) -> None:
        expected = catalog.books[0]
        resp = bookstore.get_book(expected.isbn)
        assert resp.status == 200, f"GET /Book?ISBN={expected.isbn}: {resp.status} {resp.text()}"
        assert Book.model_validate(resp.json()) == expected, "The book by ISBN differs from its catalog entry"

    def test_get_unknown_isbn_returns_error(self, bookstore: BookStoreClient) -> None:
        assert_error(bookstore.get_book("0000000000000"), 400, "1205")


@allure.story("Account")
class TestAccount:
    @pytest.mark.smoke
    def test_created_user_has_empty_profile(self, bookstore: BookStoreClient, api_user: dict[str, Any]) -> None:
        resp = bookstore.get_user(api_user["user_id"], api_user["token"])
        assert resp.status == 200, f"GET /User: {resp.status} {resp.text()}"
        profile = UserProfile.model_validate(resp.json())
        assert profile.username == api_user["username"], f"Someone else's profile: {profile.username}"
        assert profile.books == [], f"A new user already has books: {profile.books}"

    def test_create_user_returns_contract(self, bookstore: BookStoreClient) -> None:
        creds = TestData.bookstore_credentials()
        resp = bookstore.create_user(creds["username"], creds["password"])
        assert resp.status == 201, f"POST /User: {resp.status} {resp.text()}"
        # Clean up first, then check the contract: a schema failure will not leave garbage behind.
        # A cleanup failure (network) must not fail the test: the contract is already received.
        try:
            token = bookstore.generate_token(creds["username"], creds["password"]).json()["token"]
            bookstore.delete_user(resp.json()["userID"], token)
        except PlaywrightError as exc:
            logger.warning("User %s not deleted: %s", creds["username"], exc)
        user = CreatedUser.model_validate(resp.json())
        assert user.username == creds["username"], f"username in the response: {user.username}"

    @pytest.mark.parametrize(
        "weak",
        ["Aa1!", "Password!", "Passw0rdX", "passw0rd!", "PASSW0RD!"],
        ids=["too_short", "no_digit", "no_special_char", "no_uppercase", "no_lowercase"],
    )
    def test_weak_password_is_rejected(self, bookstore: BookStoreClient, weak: str) -> None:
        username = TestData.bookstore_credentials()["username"]
        assert_error(bookstore.create_user(username, weak), 400, "1300")

    def test_empty_credentials_are_rejected(self, bookstore: BookStoreClient) -> None:
        assert_error(bookstore.create_user("", ""), 400, "1200")

    def test_duplicate_user_is_rejected(self, bookstore: BookStoreClient, api_user: dict[str, Any]) -> None:
        assert_error(bookstore.create_user(api_user["username"], api_user["password"]), 406, "1204")

    def test_token_not_issued_for_wrong_password(self, bookstore: BookStoreClient, api_user: dict[str, Any]) -> None:
        resp = bookstore.generate_token(api_user["username"], "Wr0ng!pass")
        assert resp.status == 200, f"GenerateToken: {resp.status} {resp.text()}"
        token = Token.model_validate(resp.json())
        assert token.status == "Failed", f"A token was issued for a wrong password: {token}"
        assert token.token is None, f"A token was issued for a wrong password: {token}"

    def test_user_without_token_is_not_authorized(
        self, bookstore: BookStoreClient, registered_user: dict[str, Any]
    ) -> None:
        resp = bookstore.is_authorized(registered_user["username"], registered_user["password"])
        assert resp.status == 200, f"POST /Authorized: {resp.status} {resp.text()}"
        assert resp.json() is False, f"A user who never got a token is authorized: {resp.text()}"

    def test_user_with_token_is_authorized(self, bookstore: BookStoreClient, api_user: dict[str, Any]) -> None:
        resp = bookstore.is_authorized(api_user["username"], api_user["password"])
        assert resp.status == 200, f"POST /Authorized: {resp.status} {resp.text()}"
        assert resp.json() is True, f"A user with a token is not authorized: {resp.text()}"

    def test_authorization_check_rejects_wrong_password(
        self, bookstore: BookStoreClient, api_user: dict[str, Any]
    ) -> None:
        assert_error(bookstore.is_authorized(api_user["username"], "Wr0ng!pass"), 404, "1207")

    def test_authorization_check_requires_credentials(self, bookstore: BookStoreClient) -> None:
        assert_error(bookstore.is_authorized("", ""), 400, "1200")

    def test_garbage_token_is_rejected(self, bookstore: BookStoreClient, api_user: dict[str, Any]) -> None:
        assert_error(bookstore.get_user(api_user["user_id"], token="not-a-token"), 401, "1200")

    def test_profile_requires_token(self, bookstore: BookStoreClient, api_user: dict[str, Any]) -> None:
        assert_error(bookstore.get_user(api_user["user_id"], token=None), 401, "1200")


@allure.story("User collection")
class TestCollection:
    def test_added_book_appears_in_profile(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        isbn = catalog.books[0].isbn
        resp = bookstore.add_books(api_user["user_id"], api_user["token"], [isbn])
        assert resp.status == 201, f"POST /Books: {resp.status} {resp.text()}"

        profile = UserProfile.model_validate(bookstore.get_user(api_user["user_id"], api_user["token"]).json())
        assert [b.isbn for b in profile.books] == [isbn], f"Collection after adding: {profile.books}"

    def test_same_book_cannot_be_added_twice(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        isbn = catalog.books[0].isbn
        first = bookstore.add_books(api_user["user_id"], api_user["token"], [isbn])
        assert first.status == 201, f"First add: {first.status} {first.text()}"
        assert_error(bookstore.add_books(api_user["user_id"], api_user["token"], [isbn]), 400, "1210")

    def test_replaced_book_takes_the_place_of_the_old_one(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        old, new = catalog.books[0], catalog.books[1]
        added = bookstore.add_books(api_user["user_id"], api_user["token"], [old.isbn])
        assert added.status == 201, f"POST /Books: {added.status} {added.text()}"

        resp = bookstore.replace_book(api_user["user_id"], api_user["token"], old.isbn, new.isbn)

        assert resp.status == 200, f"PUT /Books/{old.isbn}: {resp.status} {resp.text()}"
        assert [b.isbn for b in UserProfile.model_validate(resp.json()).books] == [new.isbn], resp.text()
        profile = UserProfile.model_validate(bookstore.get_user(api_user["user_id"], api_user["token"]).json())
        assert [b.isbn for b in profile.books] == [new.isbn], f"Collection after replacing: {profile.books}"

    def test_book_outside_the_collection_cannot_be_replaced(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        old, new = catalog.books[0], catalog.books[1]
        assert_error(bookstore.replace_book(api_user["user_id"], api_user["token"], old.isbn, new.isbn), 400, "1206")

    def test_book_cannot_be_replaced_with_unknown_isbn(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        isbn = catalog.books[0].isbn
        added = bookstore.add_books(api_user["user_id"], api_user["token"], [isbn])
        assert added.status == 201, f"POST /Books: {added.status} {added.text()}"
        assert_error(bookstore.replace_book(api_user["user_id"], api_user["token"], isbn, "0000000000000"), 400, "1205")

    def test_replace_requires_token(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        old, new = catalog.books[0], catalog.books[1]
        assert_error(bookstore.replace_book(api_user["user_id"], None, old.isbn, new.isbn), 401, "1200")

    def test_deleted_book_leaves_the_profile(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        isbn = catalog.books[0].isbn
        added = bookstore.add_books(api_user["user_id"], api_user["token"], [isbn])
        assert added.status == 201, f"POST /Books: {added.status} {added.text()}"

        resp = bookstore.delete_book(api_user["user_id"], api_user["token"], isbn)

        assert resp.status == 204, f"DELETE /Book: {resp.status} {resp.text()}"
        profile = UserProfile.model_validate(bookstore.get_user(api_user["user_id"], api_user["token"]).json())
        assert profile.books == [], f"The book stayed in the collection: {profile.books}"

    def test_book_outside_the_collection_cannot_be_deleted(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        assert_error(bookstore.delete_book(api_user["user_id"], api_user["token"], catalog.books[0].isbn), 400, "1206")

    def test_delete_all_books_empties_the_collection(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        isbns = [b.isbn for b in catalog.books[:2]]
        added = bookstore.add_books(api_user["user_id"], api_user["token"], isbns)
        assert added.status == 201, f"POST /Books: {added.status} {added.text()}"

        resp = bookstore.delete_all_books(api_user["user_id"], api_user["token"])

        assert resp.status == 204, f"DELETE /Books: {resp.status} {resp.text()}"
        profile = UserProfile.model_validate(bookstore.get_user(api_user["user_id"], api_user["token"]).json())
        assert profile.books == [], f"Collection after deleting all: {profile.books}"

    def test_delete_requires_token(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], catalog: BookList
    ) -> None:
        assert_error(bookstore.delete_book(api_user["user_id"], None, catalog.books[0].isbn), 401, "1200")


FOREIGN_ACCESS: dict[str, Callable[[BookStoreClient, str, str, str], APIResponse]] = {
    "read_profile": lambda api, owner_id, token, isbn: api.get_user(owner_id, token),
    "add_book": lambda api, owner_id, token, isbn: api.add_books(owner_id, token, [isbn]),
    "replace_book": lambda api, owner_id, token, isbn: api.replace_book(owner_id, token, isbn, isbn),
    "delete_book": lambda api, owner_id, token, isbn: api.delete_book(owner_id, token, isbn),
    "delete_all_books": lambda api, owner_id, token, isbn: api.delete_all_books(owner_id, token),
    "delete_user": lambda api, owner_id, token, isbn: api.delete_user(owner_id, token),
}


@allure.story("Access to other users' data")
class TestForeignAccess:
    @pytest.mark.parametrize("action", FOREIGN_ACCESS, ids=list(FOREIGN_ACCESS))
    def test_token_of_another_user_is_rejected(
        self,
        bookstore: BookStoreClient,
        api_user: dict[str, Any],
        other_api_user: dict[str, Any],
        catalog: BookList,
        action: str,
    ) -> None:
        resp = FOREIGN_ACCESS[action](bookstore, api_user["user_id"], other_api_user["token"], catalog.books[0].isbn)

        assert_error(resp, 401, "1200")

    def test_rejected_foreign_access_leaves_the_owner_intact(
        self, bookstore: BookStoreClient, api_user: dict[str, Any], other_api_user: dict[str, Any]
    ) -> None:
        bookstore.delete_user(api_user["user_id"], other_api_user["token"])

        resp = bookstore.get_user(api_user["user_id"], api_user["token"])
        assert resp.status == 200, f"The owner's profile after a foreign delete attempt: {resp.status} {resp.text()}"


@allure.story("Account")
@pytest.mark.regression
def test_login_response_has_no_password(
    bookstore: BookStoreClient, registered_user: dict[str, Any], request: pytest.FixtureRequest
) -> None:
    response = bookstore.login(registered_user["username"], registered_user["password"])
    assert response.status == 200, f"POST /Login: {response.status}"
    # Only the names of the fields: the body with the password must not reach the report.
    fields = sorted(response.json())
    assert "username" in fields, f"Unexpected answer to a login: {fields}"

    # Marked here and not on the function: a failed login is not the known defect.
    request.applymarker(
        pytest.mark.xfail(
            strict=True,
            raises=AssertionError,
            reason="demoqa defect D6: POST /Account/v1/Login returns the password in plain text",
        )
    )
    assert "password" not in fields, f"Fields of the answer: {fields}"
