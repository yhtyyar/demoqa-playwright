"""Client for the demoqa Book Store API on top of Playwright APIRequestContext.

Methods return the raw APIResponse: the test decides which status to expect,
so one client serves both positive and negative scenarios.
"""

from collections.abc import Iterable

import allure
from playwright.sync_api import APIRequestContext, APIResponse


class BookStoreClient:
    def __init__(self, request: APIRequestContext) -> None:
        self.request = request

    @staticmethod
    def _auth(token: str | None) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"} if token else {}

    # Steps are opened inline (not via @allure.step): the decorator records every argument
    # as a step parameter, which would leak passwords and tokens into the public report.

    # --- Account ---

    def create_user(self, username: str, password: str) -> APIResponse:
        with allure.step(f"API: create user {username}"):
            return self.request.post("/Account/v1/User", data={"userName": username, "password": password})

    def generate_token(self, username: str, password: str) -> APIResponse:
        with allure.step(f"API: generate token for {username}"):
            return self.request.post("/Account/v1/GenerateToken", data={"userName": username, "password": password})

    def get_user(self, user_id: str, token: str | None) -> APIResponse:
        with allure.step(f"API: get profile {user_id}"):
            return self.request.get(f"/Account/v1/User/{user_id}", headers=self._auth(token))

    def delete_user(self, user_id: str, token: str) -> APIResponse:
        with allure.step(f"API: delete user {user_id}"):
            return self.request.delete(f"/Account/v1/User/{user_id}", headers=self._auth(token))

    # --- BookStore ---

    def get_books(self) -> APIResponse:
        with allure.step("API: list books"):
            return self.request.get("/BookStore/v1/Books")

    def get_book(self, isbn: str) -> APIResponse:
        with allure.step(f"API: get book {isbn}"):
            return self.request.get("/BookStore/v1/Book", params={"ISBN": isbn})

    def add_books(self, user_id: str, token: str, isbns: Iterable[str]) -> APIResponse:
        isbns = list(isbns)
        with allure.step(f"API: add books {isbns} to user {user_id}"):
            payload = {"userId": user_id, "collectionOfIsbns": [{"isbn": i} for i in isbns]}
            return self.request.post("/BookStore/v1/Books", data=payload, headers=self._auth(token))
