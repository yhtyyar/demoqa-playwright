"""What a failed test is allowed to put into the public report. Runs on local markup, without demoqa."""

from types import SimpleNamespace
from typing import Any
from uuid import uuid4

import allure
import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page, expect

from pages.book_store.login_page import LoginPage
from utils.redact import MASK

pytestmark = allure.feature("Report safety")

# The login form with the password field locked: filling it times out.
LOCKED_PASSWORD_FORM = '<input id="userName"><input id="password" type="password" disabled><button id="login"></button>'
# A login that leads nowhere: the form stays on the screen with the password typed in.
DEAD_LOGIN_FORM = LOCKED_PASSWORD_FORM.replace(" disabled", "")
# Made up for every run: a literal here looks like a real secret to a scanner. Letters and digits only, nothing
# that Playwright would escape in its call log, so a leaked value is found as is.
CANARY_PASSWORD = uuid4().hex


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


@pytest.mark.regression
def test_rejected_login_does_not_reveal_the_password(page: Page, request: pytest.FixtureRequest) -> None:
    """A failed `expect` carries a snapshot of the page, and the snapshot has the value of the password field."""
    page.set_content(DEAD_LOGIN_FORM)

    def failed_login(api_user: dict[str, Any]) -> None:
        LoginPage(page).login("canary-user", api_user["password"])
        expect(page).to_have_url("https://demoqa.com/profile", timeout=500)

    # The body of a test that uses `api_user`, run through the same pytest hooks as a real one.
    test = SimpleNamespace(
        obj=failed_login,
        funcargs={"api_user": {"password": CANARY_PASSWORD}},
        _fixtureinfo=SimpleNamespace(argnames=("api_user",)),
    )
    with pytest.raises(AssertionError) as error:
        request.node.ihook.pytest_pyfunc_call(pyfuncitem=test)

    assert "canary-user" in error.exconly()  # the snapshot is there, so the password could have been too
    assert MASK in error.exconly()
    assert CANARY_PASSWORD not in str(error.getrepr(style="short"))
