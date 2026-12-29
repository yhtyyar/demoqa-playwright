"""Client for the demoqa Book Store API on top of Playwright APIRequestContext.

Methods return the raw APIResponse: the test decides which status to expect,
so one client serves both positive and negative scenarios.
"""

from collections.abc import Iterable
from typing import Any

import allure
from playwright.sync_api import APIRequestContext, APIResponse
from playwright.sync_api import Error as PlaywrightError


class ApiRequestError(PlaywrightError):
    """A request that did not get a response (connection reset, timeout), without Playwright's call log."""


class BookStoreClient:
    def __init__(self, request: APIRequestContext) -> None:
        self.request = request

    def _send(self, method: str, url: str, **kwargs: Any) -> APIResponse:
        """Send a request. The call log of a Playwright error lists every request header, including the
        Authorization one (a JWT that also carries the password), so only the first line of the error is
        kept to stop the token from reaching the report."""
        try:
            return self.request.fetch(url, method=method, **kwargs)
        except PlaywrightError as exc:
            raise ApiRequestError(f"{method} {url}: {str(exc).splitlines()[0]}") from None

    @staticmethod
    def _auth(token: str | None) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"} if token else {}

    # Steps are opened inline (not via @allure.step): the decorator records every argument
    # as a step parameter, which would leak passwords and tokens into the public report.

    # --- Account ---

    def create_user(self, username: str, password: str) -> APIResponse:
        with allure.step(f"API: create user {username}"):
            return self._send("POST", "/Account/v1/User", data={"userName": username, "password": password})

    def generate_token(self, username: str, password: str) -> APIResponse:
        with allure.step(f"API: generate token for {username}"):
            return self._send("POST", "/Account/v1/GenerateToken", data={"userName": username, "password": password})

    def login(self, username: str, password: str) -> APIResponse:
        """The request of the /login form. Not in the Swagger description of the API."""
        with allure.step(f"API: log in as {username}"):
            return self._send("POST", "/Account/v1/Login", data={"userName": username, "password": password})

    def is_authorized(self, username: str, password: str) -> APIResponse:
        """`true` only for a user who has a valid token issued by GenerateToken."""
        with allure.step(f"API: check authorization of {username}"):
            return self._send("POST", "/Account/v1/Authorized", data={"userName": username, "password": password})

    def get_user(self, user_id: str, token: str | None) -> APIResponse:
        with allure.step(f"API: get profile {user_id}"):
            return self._send("GET", f"/Account/v1/User/{user_id}", headers=self._auth(token))

    def delete_user(self, user_id: str, token: str) -> APIResponse:
        with allure.step(f"API: delete user {user_id}"):
            return self._send("DELETE", f"/Account/v1/User/{user_id}", headers=self._auth(token))

    # --- BookStore ---

    def get_books(self) -> APIResponse:
        with allure.step("API: list books"):
            return self._send("GET", "/BookStore/v1/Books")

    def get_book(self, isbn: str) -> APIResponse:
        with allure.step(f"API: get book {isbn}"):
            return self._send("GET", "/BookStore/v1/Book", params={"ISBN": isbn})

    def add_books(self, user_id: str, token: str, isbns: Iterable[str]) -> APIResponse:
        isbns = list(isbns)
        with allure.step(f"API: add books {isbns} to user {user_id}"):
            payload = {"userId": user_id, "collectionOfIsbns": [{"isbn": i} for i in isbns]}
            return self._send("POST", "/BookStore/v1/Books", data=payload, headers=self._auth(token))

    def replace_book(self, user_id: str, token: str | None, old_isbn: str, new_isbn: str) -> APIResponse:
        with allure.step(f"API: replace book {old_isbn} with {new_isbn} for user {user_id}"):
            return self._send(
                "PUT",
                f"/BookStore/v1/Books/{old_isbn}",
                data={"userId": user_id, "isbn": new_isbn},
                headers=self._auth(token),
            )

    def delete_book(self, user_id: str, token: str | None, isbn: str) -> APIResponse:
        with allure.step(f"API: delete book {isbn} of user {user_id}"):
            return self._send(
                "DELETE", "/BookStore/v1/Book", data={"isbn": isbn, "userId": user_id}, headers=self._auth(token)
            )

    def delete_all_books(self, user_id: str, token: str | None) -> APIResponse:
        with allure.step(f"API: delete all books of user {user_id}"):
            return self._send("DELETE", "/BookStore/v1/Books", params={"UserId": user_id}, headers=self._auth(token))
