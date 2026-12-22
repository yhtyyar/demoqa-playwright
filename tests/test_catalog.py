"""Book Store catalogue UI: search, book card, and agreement with the API."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from api.bookstore_client import BookStoreClient
from api.models import Book, BookList
from config.settings import Settings
from pages.book_store.books_page import BooksPage

pytestmark = allure.feature("Book Store: catalogue")


@pytest.fixture(scope="module")
def catalog(bookstore: BookStoreClient) -> BookList:
    resp = bookstore.get_books()
    assert resp.status == 200, f"GET /Books: {resp.status} {resp.text()}"
    return BookList.model_validate(resp.json())


@allure.story("Catalogue list")
class TestCatalogList:
    @pytest.mark.smoke
    def test_ui_lists_every_book_of_the_api(self, page: Page, catalog: BookList) -> None:
        books = BooksPage(page).open()

        expect(books.titles).to_have_text([b.title for b in catalog.books])

    @pytest.mark.regression
    def test_row_shows_author_and_publisher_of_the_api(self, page: Page, catalog: BookList) -> None:
        books = BooksPage(page).open()
        book = catalog.books[0]

        row = books.row(book.title)

        expect(row.get_by_role("cell").nth(2)).to_have_text(book.author)
        expect(row.get_by_role("cell").nth(3)).to_have_text(book.publisher)

    @pytest.mark.regression
    def test_search_keeps_only_matching_books(self, page: Page, catalog: BookList) -> None:
        books = BooksPage(page).open()
        expected = [b.title for b in catalog.books if "javascript" in b.title.lower()]
        assert len(expected) < len(catalog.books), "The query must filter something out to prove anything"

        books.search_box.fill("javascript")

        expect(books.titles).to_have_text(expected)

    @pytest.mark.regression
    def test_search_without_match_shows_no_rows(self, page: Page) -> None:
        books = BooksPage(page).open()
        expect(books.rows).not_to_have_count(0)

        books.search_box.fill("no such book zzz")

        expect(books.rows).to_have_count(0)


@allure.story("Book card")
class TestBookCard:
    @pytest.mark.regression
    def test_title_link_opens_the_card_of_that_book(self, page: Page, catalog: BookList) -> None:
        books = BooksPage(page).open()
        book = catalog.books[0]

        books.book_link(book.title).click()

        expect(page).to_have_url(re.compile(rf"{re.escape(Settings.BASE_URL)}/books\?search={book.isbn}$"))
        expect(books.card_field("ISBN")).to_have_text(book.isbn)
        expect(books.card_field("title")).to_have_text(book.title)

    @pytest.mark.regression
    def test_card_shows_the_book_of_the_api(self, page: Page, bookstore: BookStoreClient, catalog: BookList) -> None:
        isbn = catalog.books[1].isbn
        resp = bookstore.get_book(isbn)
        assert resp.status == 200, f"GET /Book?ISBN={isbn}: {resp.status} {resp.text()}"
        book = Book.model_validate(resp.json())
        books = BooksPage(page)

        page.goto(f"{Settings.BASE_URL}{books.path}?search={isbn}", wait_until="domcontentloaded")

        expect(books.card_field("title")).to_have_text(book.title)
        expect(books.card_field("subtitle")).to_have_text(book.subTitle)
        expect(books.card_field("author")).to_have_text(book.author)
        expect(books.card_field("publisher")).to_have_text(book.publisher)
        expect(books.card_field("pages")).to_have_text(str(book.pages))
        expect(books.card_field("description")).to_have_text(book.description)
        expect(books.card_field("website")).to_have_text(book.website)

    @pytest.mark.regression
    def test_back_button_returns_to_the_list(self, page: Page, catalog: BookList) -> None:
        books = BooksPage(page).open()
        books.book_link(catalog.books[0].title).click()

        books.back_button.click()

        expect(books.titles).to_have_text([b.title for b in catalog.books])
