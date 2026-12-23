# Code style guide — DemoQA Automation

## 1. General principles

- **Language:** Python 3.11+
- **Language of comments and documentation:** English
- **Formatting and linting:** `ruff format` and `ruff check` (line length 120), types — `mypy` (strict)
- **File names:** `snake_case.py`

## 2. Naming

| Element            | Style            | Example                      |
|--------------------|------------------|------------------------------|
| Modules / files    | `snake_case`     | `text_box_page.py`           |
| Classes            | `PascalCase`     | `TextBoxPage`                |
| Methods / functions| `snake_case`     | `fill_form()`                |
| Constants          | `UPPER_SNAKE`    | `BASE_URL`                   |
| Locators           | `snake_case` properties | `name_field`        |
| pytest fixtures    | `snake_case`     | `def page(browser):`         |
| Test classes       | `Test` + `PascalCase` | `TestTextBox`           |
| Test methods       | `test_` + `snake_case` | `test_submit_valid_data` |

## 3. Page Object structure

```python
"""Short description of the page."""

from typing import Self

from playwright.sync_api import Locator

from pages.base_page import BasePage


class ExamplePage(BasePage):
    """https://demoqa.com/example."""

    path = "/example"

    @property
    def name_field(self) -> Locator:
        return self.page.get_by_placeholder("Full Name")

    @property
    def output(self) -> Locator:
        return self.page.locator("#output")

    def fill_name(self, name: str) -> Self:
        self.name_field.fill(name)
        return self
```

### Page Object rules
- `BasePage` provides only `page`, `path`, `open()` (navigation plus a wait for the app shell, raising `SiteUnavailableError`) and `navigate()` (navigation only); a subclass needs no `__init__` or `open()`
  (override `open()` only when the page has to wait for its own element).
- A Page Object holds **locators and scenarios**; assertions are made by the test via `expect(locator)`:
  `expect` waits on its own, while «get the text / is it visible» methods return a DOM snapshot and cause races.
- Locators by priority: `get_by_role` → `get_by_label` / `get_by_placeholder` / `get_by_text` → `#id` →
  CSS. XPath and `nth-child` only when there is no other way, with a comment explaining why.
- JS via `page.evaluate` only in exceptional cases; clicks and input only through Playwright actions
  (no `force=True` or `dispatch_event`: they bypass the actionability checks Playwright exists for).

## 4. Test structure

```python
@pytest.mark.smoke
def test_descriptive_name(self, page: Page) -> None:
    """What the test checks, in one sentence."""
    page_object = PageObject(page).open()

    page_object.perform_action()

    expect(page_object.output).to_have_text("Expected text")
```

### Test rules
- Every test is independent and idempotent; data comes from the `TestData` factories, files from `tmp_path`
- Structure: **Arrange → Act → Assert**
- Expected text is exact (`to_have_text`, `EXPECTED_MESSAGES`), not «non-empty»; no `if` or loops in a test body
- Negative checks use `to_be_hidden()` / `to_have_count(0)`: they pass at once when the element is absent
- Identical scenarios use `@pytest.mark.parametrize` with readable `ids`
- Markers: `smoke` (critical path), `regression`, `ui`, `slow`, `api`, `a11y`; an unregistered marker is an error
- Allure: `pytestmark = allure.feature(...)` in the module, `allure.story(...)` on the class. Smoke tests get `critical` severity automatically (`conftest.py`)
- Never log credentials or tokens in Allure: open steps with `with allure.step(...)` instead of `@allure.step` on methods that take a password or token

## 5. Imports

Order (PEP 8):
1. Standard library
2. Third-party packages
3. Local modules

```python
import os
from pathlib import Path

import pytest
from playwright.sync_api import Page

from pages.base_page import BasePage
from config.settings import Settings
```

## 6. Docstrings

- Public classes — required; methods — when the name does not explain the behaviour
- Format: Google style

```python
def fill_form(self, name: str, email: str) -> Self:
    """Fill in the form.

    Args:
        name: The user's full name.
        email: The user's email.
    """
```

## 7. Type Hints

- Required for all public methods
- Return type `-> Self` for method chaining
- Modern syntax: `str | None`, `list[str]`

## 8. Waiting

- **Forbidden:** `time.sleep()`, `page.wait_for_timeout()`, `wait_for_load_state("networkidle")`
- **Recommended:** `expect()` and the auto-waiting of Playwright actions
- The default timeout is set in `Settings` and the fixtures; a page's own delay (5 s) is a named constant

## 9. Git commits

### Format:
```
<type>(<scope>): <description>
```

### Types:
| Type       | Purpose                             |
|------------|-------------------------------------|
| `feat`     | New functionality                   |
| `fix`      | Bug fix                             |
| `docs`     | Documentation                       |
| `style`    | Formatting (no logic change)        |
| `refactor` | Refactoring                         |
| `test`     | Adding / changing tests             |
| `chore`    | Maintenance, dependencies, CI       |

### Examples:
```
feat(pages): add PracticeFormPage
test(elements): assert exact result texts in Text Box
docs(project): update the test plan
fix(conftest): attach the trace when a test fails
chore(deps): bump playwright to 1.66.1
```

### Rules:
- The description is in English, in the imperative mood (`add`, `fix`, `replace`)
- The commit body explains why the change is made, not what changed
- No trailing period
- At most 72 characters in the first line

## 10. Git branching

| Branch          | Purpose                 |
|-----------------|-------------------------|
| `main`          | Stable version          |
| `feature/<name>`| New functionality       |
| `fix/<name>`    | Fix                     |
