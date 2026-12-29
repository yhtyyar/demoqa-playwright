"""Profile page (Book Store): the user's book collection."""

from typing import Self

import allure
from playwright.sync_api import Locator, Response

from pages.base_page import BasePage


class ProfilePage(BasePage):
    """https://demoqa.com/profile."""

    path = "/profile"

    @allure.step("UI: open the profile")
    def open(self) -> Self:
        return super().open()

    @property
    def user_name(self) -> Locator:
        return self.page.locator("#userName-value")

    @property
    def guest_notice(self) -> Locator:
        """What a visitor without a session sees instead of the profile."""
        return self.page.get_by_text("you are not logged into the Book Store")

    @property
    def logout_button(self) -> Locator:
        return self.page.get_by_role("button", name="Logout")

    @property
    def book_rows(self) -> Locator:
        """Books of the collection: each one has its own delete icon."""
        return self.page.locator("[id^='delete-record-']")

    def book_link(self, title: str) -> Locator:
        return self.page.get_by_role("link", name=title, exact=True)

    @allure.step("UI: {button} and confirm")
    def confirm(self, button: str) -> Response:
        """Press «Delete All Books» or «Delete Account», confirm, and return the answer to the DELETE request."""
        self.page.get_by_role("button", name=button, exact=True).click()
        with self.page.expect_response(lambda response: response.request.method == "DELETE") as deletion:
            self.page.locator("#closeSmallModal-ok").click()
        return deletion.value

    @allure.step("UI: delete book {isbn} from the profile")
    def delete_book(self, isbn: str) -> Self:
        self.page.locator(f"#delete-record-{isbn}").click()
        # Confirming in the demoqa modal ends with the alert «Book deleted.»: the handler accepts it,
        # and expect_event guarantees the dialog really appeared.
        self.page.once("dialog", lambda dialog: dialog.accept())
        with self.page.expect_event("dialog"):
            self.page.locator("#closeSmallModal-ok").click()
        return self
