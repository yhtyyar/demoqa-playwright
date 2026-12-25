"""What a failed test is allowed to put into the public report. Runs on local markup, without demoqa."""

import allure
import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page, expect

from pages.book_store.login_page import LoginPage

pytestmark = allure.feature("Report safety")

# The login form with the password field locked: filling it times out.
LOCKED_PASSWORD_FORM = '<input id="userName"><input id="password" type="password" disabled><button id="login"></button>'
# No characters that Playwright would escape in its call log, so a leaked value is found as is.
CANARY_PASSWORD = "Canary-Passw0rd-7f3a"


@pytest.mark.regression
def test_failed_password_entry_does_not_reveal_the_password(page: Page) -> None:
    """Allure, JUnit and the CI log get the error text, and Playwright's call log quotes the value of `fill`."""
    page.set_content(LOCKED_PASSWORD_FORM)
    page.set_default_timeout(1_000)
    login = LoginPage(page)

    with pytest.raises(PlaywrightError) as error:
        login.login("canary-user", CANARY_PASSWORD)

    expect(login.username_field).to_have_value("canary-user")  # the failure is on the password, not before it
    assert CANARY_PASSWORD not in error.exconly()
    assert CANARY_PASSWORD not in repr(error.value)
    # The whole report entry, chained exceptions included.
    assert CANARY_PASSWORD not in str(error.getrepr(style="short"))
