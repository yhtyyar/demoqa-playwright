"""Book Store catalogue page: the public list of books and a single book card."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage


class BooksPage(BasePage):
    """https://demoqa.com/books.

    The page loads the catalogue from `GET /BookStore/v1/Books`. A title link leads to the book card,
    `/books?search=<isbn>`, which loads `GET /BookStore/v1/Book?ISBN=<isbn>`.
    """

    path = "/books"

    @property
    def search_box(self) -> Locator:
        return self.page.get_by_placeholder("Type to search")

    @property
    def title_column(self) -> Locator:
        """Table header: visible once the table is rendered, even when there are no rows."""
        return self.page.get_by_role("columnheader", name="Title")

    @property
    def rows(self) -> Locator:
        return self.page.locator("tbody").get_by_role("row")

    @property
    def titles(self) -> Locator:
        return self.page.locator("tbody").get_by_role("link")

    @property
    def navigation(self) -> Locator:
        """The left-hand menu: present while the application itself is alive."""
        return self.page.get_by_text("Book Store Application", exact=True)

    def open_card(self, isbn: str) -> Self:
        """Open the card of a book directly, as a link from the list does."""
        self.navigate(f"{self.path}?search={isbn}")
        return self.wait_for_app()

    def row(self, title: str) -> Locator:
        return self.rows.filter(has=self.book_link(title))

    def book_link(self, title: str) -> Locator:
        return self.page.get_by_role("link", name=title, exact=True)

    def card_field(self, name: str) -> Locator:
        """Value on the book card by field: ISBN, title, subtitle, author, publisher, pages, description, website.

        Every field is a `<name>-wrapper` row with a caption label and a value label; the value labels share one
        duplicated id, so the second label of the row is used.
        """
        return self.page.locator(f"#{name}-wrapper label").last

    @property
    def back_button(self) -> Locator:
        return self.page.get_by_role("button", name="Back To Book Store")
