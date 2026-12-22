"""Fixtures for the test package."""

from typing import Any

import allure
import pytest
from playwright.sync_api import BrowserContext

from api.bookstore_client import BookStoreClient
from api.models import Book, BookList
from config.settings import Settings


@pytest.fixture(scope="session")
def catalog(bookstore: BookStoreClient) -> BookList:
    """The Book Store catalogue, fetched once per worker: the books do not change during a run."""
    resp = bookstore.get_books()
    assert resp.status == 200, f"GET /Books: {resp.status} {resp.text()}"
    return BookList.model_validate(resp.json())


@pytest.fixture(scope="session")
def book(catalog: BookList) -> Book:
    """The first book of the catalogue."""
    return catalog.books[0]


@pytest.fixture
def logged_in_context(context: BrowserContext, api_user: dict[str, Any]) -> BrowserContext:
    """A user session without a UI login: the same cookies the /login form sets.

    The form login is checked once in its own test; for the other tests it is only
    a precondition, so the API replaces it — faster and more stable.
    """
    with allure.step(f"Precondition: session of {api_user['username']} in cookies"):
        context.add_cookies(
            [
                {"name": name, "value": api_user[key], "url": Settings.BASE_URL}
                for name, key in (
                    ("userID", "user_id"),
                    ("userName", "username"),
                    ("token", "token"),
                    ("expires", "expires"),
                )
            ]
        )
    return context
