"""Book Store catalogue page: the public list of books."""

from playwright.sync_api import Locator

from pages.base_page import BasePage


class BooksPage(BasePage):
    """https://demoqa.com/books.

    The page loads the catalogue from `GET /BookStore/v1/Books`.
    """

    path = "/books"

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
