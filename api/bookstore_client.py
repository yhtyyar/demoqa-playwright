"""Клиент demoqa Book Store API поверх Playwright APIRequestContext.

Методы возвращают сырой APIResponse: тест сам решает, какой статус ожидать,
поэтому один клиент обслуживает и позитивные, и негативные сценарии.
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

    # --- Account ---

    @allure.step("API: создать пользователя {username}")
    def create_user(self, username: str, password: str) -> APIResponse:
        return self.request.post("/Account/v1/User", data={"userName": username, "password": password})

    @allure.step("API: получить токен для {username}")
    def generate_token(self, username: str, password: str) -> APIResponse:
        return self.request.post("/Account/v1/GenerateToken", data={"userName": username, "password": password})

    @allure.step("API: получить профиль {user_id}")
    def get_user(self, user_id: str, token: str | None) -> APIResponse:
        return self.request.get(f"/Account/v1/User/{user_id}", headers=self._auth(token))

    @allure.step("API: удалить пользователя {user_id}")
    def delete_user(self, user_id: str, token: str) -> APIResponse:
        return self.request.delete(f"/Account/v1/User/{user_id}", headers=self._auth(token))

    # --- BookStore ---

    @allure.step("API: список книг")
    def get_books(self) -> APIResponse:
        return self.request.get("/BookStore/v1/Books")

    @allure.step("API: книга {isbn}")
    def get_book(self, isbn: str) -> APIResponse:
        return self.request.get("/BookStore/v1/Book", params={"ISBN": isbn})

    @allure.step("API: добавить книги {isbns} пользователю {user_id}")
    def add_books(self, user_id: str, token: str, isbns: Iterable[str]) -> APIResponse:
        payload = {"userId": user_id, "collectionOfIsbns": [{"isbn": i} for i in isbns]}
        return self.request.post("/BookStore/v1/Books", data=payload, headers=self._auth(token))
