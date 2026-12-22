"""Home page: site availability. Other smoke scenarios are marked `@pytest.mark.smoke` in their modules."""

import allure
import pytest
from playwright.sync_api import Page, expect

from config.settings import Settings


@allure.feature("Home")
@pytest.mark.smoke
def test_homepage_loads(page: Page) -> None:
    response = page.goto(Settings.BASE_URL)

    assert response is not None, "No response from the home page"
    assert response.ok, f"The home page returned an error: {response.status}"
    expect(page.locator(".category-cards")).to_be_visible()
