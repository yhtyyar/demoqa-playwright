"""Network behaviour of the Book Store catalogue: the real request and mocked responses (`page.route`)."""

import allure
import pytest
from playwright.sync_api import Page, Response, expect

from api.models import BookList
from pages.book_store.books_page import BooksPage

pytestmark = allure.feature("Network")

CATALOG_URL = "**/BookStore/v1/Books"


def is_catalog_request(response: Response) -> bool:
    return response.url.endswith("/BookStore/v1/Books") and response.request.method == "GET"


@allure.story("Real request")
class TestCatalogRequest:
    @pytest.mark.smoke
    def test_page_renders_the_books_it_requested(self, page: Page) -> None:
        books = BooksPage(page)

        with page.expect_response(is_catalog_request) as response_info:
            books.open()

        response = response_info.value
        assert response.status == 200, f"GET /Books: {response.status}"
        catalog = BookList.model_validate(response.json())
        expect(books.titles).to_have_text([book.title for book in catalog.books])


@allure.story("Mocked responses")
class TestCatalogMocks:
    @pytest.mark.regression
    def test_empty_catalog_shows_no_rows(self, page: Page) -> None:
        page.route(CATALOG_URL, lambda route: route.fulfill(status=200, json={"books": []}))
        books = BooksPage(page)

        with page.expect_response(is_catalog_request):
            books.open()

        expect(books.title_column).to_be_visible()
        expect(books.rows).to_have_count(0)

    @pytest.mark.regression
    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason="demoqa defect: when GET /BookStore/v1/Books fails with 500 the whole React app unmounts "
        "and the page is blank instead of showing an error",
    )
    def test_server_error_keeps_the_page_usable(self, page: Page) -> None:
        page.route(CATALOG_URL, lambda route: route.fulfill(status=500, json={"code": "1", "message": "boom"}))
        books = BooksPage(page)

        # `navigate`, not `open`: the blank page is the behaviour under test, not a site outage.
        with page.expect_response(is_catalog_request):
            books.navigate()

        expect(books.navigation).to_be_visible(timeout=3000)
