# demoqa-playwright

[![CI](https://github.com/yhtyyar/demoqa-playwright/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/yhtyyar/demoqa-playwright/actions/workflows/tests.yml)
[![Allure Report](https://img.shields.io/badge/Allure_Report-GitHub_Pages-2ea44f?logo=testinglibrary&logoColor=white)](https://yhtyyar.github.io/demoqa-playwright/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Playwright](https://img.shields.io/badge/Playwright-1.66-45ba4b?logo=playwright&logoColor=white)](https://playwright.dev/python/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![mypy](https://www.mypy-lang.org/static/mypy_badge.svg)](https://mypy-lang.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

End-to-end and API tests for the public practice site [demoqa.com](https://demoqa.com), written with
Playwright, pytest and Allure (Python, sync API).

UI tests run on Chromium, Firefox and WebKit; API tests run once, without a browser.
Python 3.11+ (CI runs 3.12), strict `mypy`, `ruff`, CI on GitHub Actions.

**[Allure report](https://yhtyyar.github.io/demoqa-playwright/)** — results of all three browsers in one report,
published from `main` (see [Reports](#reports)).

---

## What is in the project

| Area | Where | What it does |
| --- | --- | --- |
| **API layer** | `api/` | Book Store client on Playwright `APIRequestContext`; responses are validated by pydantic models, so a contract change fails as a schema error and not as a UI timeout |
| **Hybrid tests** | `tests/test_book_store.py` | User and books are prepared through the API, checked in the UI, and the other way round (delete in UI → verify on the backend). The login form is exercised once; other tests get the session from cookies |
| **Page Objects** | `pages/` | A page object holds locators and page scenarios; assertions live in the test and use `expect()`, so waiting is Playwright's auto-wait (inside page objects `expect` only waits for readiness). Locators are a mix of element `id`s and roles, placeholders, titles and text |
| **Test data** | `config/test_data.py` | Faker factories return fresh data per call; API users are created and deleted by the `api_user` fixture |
| **Playwright features** | `tests/test_alerts_frames_windows.py`, `tests/test_elements_extended.py`, `tests/test_network.py`, `tests/test_interactions.py` | Dialogs (`page.once("dialog")` + `expect_event`), new tabs (`context.expect_page()`), nested `frame_locator()`, downloads and uploads, the real HTTP status of link clicks and the catalogue request (`expect_response`), mocked responses (`page.route`), native drag-and-drop (`drag_to`), hover widgets |
| **Failure artifacts** | `conftest.py` | A failed UI test gets a screenshot and a Playwright trace attached to Allure (`npx playwright show-trace trace.zip`) and uploaded as a CI artifact. Tests that log in with a temporary API user run without a trace, because a trace stores the typed password and the session cookie; they keep the screenshot |
| **Accessibility** | `tests/test_accessibility.py` | axe-core on five key pages against a reviewed baseline of known violations (see [Accessibility](#accessibility)) |
| **Cross-browser** | CI matrix | Chromium, Firefox, WebKit. Results are told apart in Allure by a `browser` parameter and parent suite |
| **Tooling** | `pyproject.toml` | `ruff` (lint + format), `mypy --strict`, `pytest --strict-markers`, `pre-commit` |

## Design decisions and known limits

- **Tests run against a public site I do not control.** Outages, slow responses and content changes are possible.
  Ad and analytics hosts are blocked at the network level (`context.route`) and the leftover containers are hidden by
  an init script; both are there because ad frames intercept clicks on demoqa.
- **Reruns exist only in CI and only for infrastructure errors.** demoqa sometimes resets the connection for its
  JavaScript bundle, which leaves a blank page or breaks an API call. `BasePage.open()` turns that into a
  `SiteUnavailableError`, the API client into an `ApiRequestError`, and CI (`pytest-rerunfailures`, 2 retries,
  `--only-rerun`) reruns only those and `net::ERR_` / `ECONNRESET` errors. A failed assertion in a test is never rerun.
  The trade-off: an app that does not render at all is classed as "site unavailable" and retried, so an intermittent
  defect of that kind could pass on a retry; a stable one stays red. Every rerun is listed in the job Summary as
  flaky, and Allure files infrastructure failures under "Site unavailable / network". Locally nothing is rerun, and a
  failed session-scoped fixture (for example the book catalog) is cached by pytest, so one network error fails every
  test of that worker that needs it; rerun the failed tests with `--lf`.
- **Own fixtures instead of `pytest-playwright`.** The fixtures in `conftest.py` are driven by environment variables
  (convenient for Docker/CI) and attaches the trace and screenshot to Allure on failure. `pytest-playwright` would be
  the default choice for a new project; here the custom fixtures are kept because of those two needs.
- **Real delays are not hidden.** Dynamic Properties and Timer Alert depend on a 5-second delay of the page;
  they wait with `expect(..., timeout=7000)` and are marked `slow`. There are no `sleep()`/`wait_for_timeout()` calls.
- **Parallelism is modest** (`-n 2 --dist loadfile` in CI) to keep the load on the public site low.
- **Known demoqa defects are `xfail(strict=True)`, not hidden.** Sixteen are written up with steps in
  [docs/KNOWN_DEFECTS.md](docs/KNOWN_DEFECTS.md), nine of them are watched by a test that describes the correct behaviour
  (deleted records come back in Web Tables, the result window of Practice Form does not close, the login response
  contains the password). The marker is applied right before the check of the defect, so a failure on the way to it is
  still a failure. A strict xfail turns into a failure the day the site is fixed, which is the signal to drop the marker.
- **A page counts as open only when the header logo has loaded.** The logo has no reserved size, so its arrival
  shifts the whole page down. A click, hover or drag made in that ~50 ms window lands on the neighbouring element.
  It happens on a slow runner (Firefox and WebKit on a Linux CI) and never showed up on a fast local machine, and the
  `load` event is no help because the logo is requested after it. `BasePage.wait_for_app()` therefore waits for the
  logo `img` to be `complete`.
- **Not covered yet:** Resizable, Selectable, Dragabble, Select Menu, Book Store registration (`/register`),
  calendar clicks on the Date Picker page and visual checks. The Broken Links test of the broken URL depends on an external service
  (the-internet.herokuapp.com).
- Faker data is random and the seed is not logged, so a failed run with generated data cannot be replayed exactly.

## Architecture

```mermaid
graph TD
    subgraph src["Source"]
        C["config/<br/>Settings, TestData"]
        API["api/<br/>Book Store client, pydantic models"]
        P["pages/<br/>Page Objects"]
        T["tests/<br/>UI, API, hybrid"]
        F["conftest.py<br/>fixtures, Allure hooks"]
    end

    subgraph ci["CI: GitHub Actions"]
        L["lint<br/>ruff, mypy"]
        A["api"]
        U["ui matrix<br/>chromium, firefox, webkit"]
        R["Allure report<br/>gh-pages"]
    end

    C & API & P --> T
    F --> T
    L --> A & U --> R
```

| Decision | Why |
| --- | --- |
| Sync Playwright API | Simple control flow and readable stack traces; the suite does not need async |
| Page Object holds locators, test holds `expect` | Auto-waiting assertions without snapshot getters such as `get_text()`; a page object cannot hide a missing wait |
| `BasePage` is only `path` + `open()` | Thin wrappers around `click`/`fill` add nothing over the Playwright API; assertions stay in the test |
| API users created and deleted via fixture | Tests are independent and leave no data on the site |
| `fail-fast: false` in the matrix | A failure in one browser does not hide the results of the others |

## Reports

| Where | What |
| --- | --- |
| Allure report on GitHub Pages | Built from `main` by the `deploy-allure-report` job: all browsers in one report, trend history, failure categories (site/network, contract violations, product defects, test defects). Published to the `gh-pages` branch |
| CI Summary | Flaky tests (passed after a rerun) per job |
| CI artifacts | JUnit XML, screenshots and traces of failed tests |
| Locally | `allure serve reports/allure-results` (needs the Allure CLI) |

In Allure use the **Suites** tab (the first level is the browser) or the `browser` tag to filter one engine.

## Accessibility

`pytest -m a11y` scans Practice Form, Text Box, Web Tables, Login and Book Store with
[axe-core](https://github.com/dequelabs/axe-core) (through `axe-playwright-python`, pinned: it ships the rule set).

demoqa is not accessible, so "no violations" would be a permanently red test. Instead,
[`tests/a11y_baseline.json`](tests/a11y_baseline.json) records the known **critical** and **serious** violations of
each page as `rule id → number of elements` (unlabelled inputs, images without `alt`, nameless buttons and links,
low-contrast book titles), and a test fails on any difference:

- `NEW` — a rule or an element that is not in the baseline;
- `GONE` — a violation was fixed; the baseline has to be lowered, otherwise the defect could return unnoticed.

The full axe report (JSON and a readable list) is attached to every test in Allure, passed or failed. After reviewing
a difference, copy the `actual:` line of the failure message into the baseline.

Limits: only the initial state of each page is scanned; counts are compared, not selectors, so one broken element
replacing another goes unnoticed; ad containers and the footer are hidden by the suite and therefore not checked;
the baseline is reviewed on Chromium, so the tests are skipped on Firefox and WebKit. Automated rules find only part
of accessibility problems and do not replace a manual audit.

## Test coverage

The suite collects 173 tests (`pytest --collect-only -q`): 136 UI and 37 API; parametrised cases are counted
separately.

| Section | Pages | Notes |
| --- | --- | --- |
| Elements | Text Box, Check Box, Radio Button, Web Tables, Buttons, Links, Broken Links - Images, Upload and Download, Dynamic Properties | Exact result texts; real HTTP statuses on Links; link and image targets checked through the request context; Check Box through ARIA roles |
| Forms | Practice Form | Every field (calendar date of birth, subjects autocomplete, hobbies, picture, state and city) checked in the result modal; required fields, invalid mobile and email, input length limit |
| Alerts, Frame & Windows | Alerts, Browser Windows, Frames, Nested Frames, Modal Dialogs | `dialog` API, `expect_page()`, nested `frame_locator()` |
| Widgets | Accordian, Auto Complete, Date Picker, Menu, Progress Bar, Slider, Tabs, Tool Tips | One-open-at-a-time accordion, hover menus and tooltips, the bar filled to 100% and reset, chips of the multi-value input |
| Interactions | Droppable, Sortable | jQuery UI drop targets (simple, accept, greedy / not greedy, revert) and react-dnd lists and grid |
| Network | Book Store catalogue | The real catalogue request matched with the table, mocked empty and 500 responses |
| Home | Main page | Availability |
| Known defects | Web Tables, Practice Form, Profile, unknown address | Strict `xfail` tests, see [docs/KNOWN_DEFECTS.md](docs/KNOWN_DEFECTS.md) |
| Accessibility | Practice Form, Text Box, Web Tables, Login, Book Store | axe-core critical and serious violations against the baseline (Chromium) |
| Book Store UI + API | Login, Profile, Catalogue | API-prepared session, cross-layer checks, rejected logins, logout, search, book card against the API |
| Book Store API | Account, BookStore | Schemas, error codes, `/Authorized`, adding, replacing and deleting books, 401 for every access to another user's data (no browser) |

## Tech stack

| Tool | Role |
| --- | --- |
| Python 3.11+ | Language |
| Playwright 1.66 | Browser automation and API client |
| pytest 9, pytest-xdist, pytest-rerunfailures | Runner, parallel run, CI-only retries of infrastructure errors |
| allure-pytest | Reports with steps, labels, categories |
| axe-playwright-python | Accessibility rules (axe-core) |
| pydantic | API response schemas |
| Faker | Test data |
| ruff, mypy (strict) | Lint and format, type check |
| pre-commit | `ruff` and whitespace/YAML checks at commit time (`mypy` is not among the hooks) |
| Docker (+ gosu) | Same environment on any machine; CI checks that the image builds |
| GitHub Actions | Lint → API + browser matrix → report |

## Quick start

```bash
git clone https://github.com/yhtyyar/demoqa-playwright.git
cd demoqa-playwright
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt                    # runtime + ruff, mypy, pre-commit
playwright install chromium                            # firefox, webkit if needed
cp .env.example .env
```

```bash
pytest -m smoke                                  # critical path
pytest -m api                                    # API only, no browser
pytest -m a11y                                   # accessibility, Chromium
pytest -m "not api" -n 2 --dist loadfile         # all UI tests, 2 workers
BROWSER=firefox pytest -m "not api"              # another engine
HEADLESS=false pytest -m smoke                   # watch it run
```

Docker (the image is pinned to the Playwright version from `requirements.txt`):

```bash
docker compose run --rm smoke              # smoke on Chromium
docker compose run --rm api                # API tests
docker compose run --rm tests-firefox      # full UI on Firefox
```

Results land in `reports/` on the host. Quality gate: `ruff check . && ruff format --check . && mypy`.
CI runs all three; `pre-commit` runs only the `ruff` ones.

## Project structure

```text
demoqa-playwright/
├── .github/workflows/tests.yml    # lint → api + ui matrix → report; Allure → gh-pages
├── api/                           # Book Store client and pydantic models
├── config/                        # Settings (env), TestData (Faker factories)
├── pages/                         # Page Objects: elements, forms, alerts_frame_windows, widgets, interactions, book_store
├── tests/
│   ├── api/                       # Book Store API
│   ├── test_accessibility.py      # axe-core, baseline in a11y_baseline.json
│   ├── test_book_store.py         # API + UI scenarios, login and logout
│   ├── test_catalog.py            # catalogue UI against the API
│   ├── test_network.py            # real and mocked catalogue requests
│   ├── test_report_safety.py      # no password in the error of a failed or rejected login (local markup)
│   ├── test_elements*.py          # Elements
│   ├── test_forms.py              # Practice Form
│   ├── test_interactions.py       # Droppable, Sortable
│   ├── test_alerts_frames_windows.py
│   ├── test_widgets.py
│   └── test_smoke.py              # site availability
├── utils/                         # logger, a11y baseline comparison, masking of secrets
├── conftest.py                    # browser/context/page, API client, Allure hooks
├── pyproject.toml                 # ruff, mypy, pytest
├── requirements.txt               # runtime (also installed in the Docker image)
├── requirements-dev.txt           # + ruff, mypy, pre-commit
├── Dockerfile, docker-compose.yml, entrypoint.sh
└── docs/                          # style guide, contributing, test plan, test cases
```

## CI

| Event | What runs |
| --- | --- |
| Pull request → `main` | lint, Docker image build, API tests, all UI tests on Chromium, Firefox and WebKit |
| Push to `main` | lint, Docker image build, API tests, all UI tests on Chromium, Firefox and WebKit, Allure publish |
| Manual dispatch | lint, Docker image build, API tests and UI tests on all three browsers; the `marker` input sets the `pytest -m` expression for UI tests. The Allure report is not published |

## Docs

- [Style guide](docs/STYLE_GUIDE.md) · [Contributing](docs/CONTRIBUTING.md)
- [Test plan](docs/test_plan.md) · [Test cases](docs/test_cases.md) · [Bug report template](docs/bug_report_template.md)

## Author

**Yhtyyar Kadyrov** — QA Automation Engineer · [GitHub](https://github.com/yhtyyar) · [Email](mailto:kadyrow1506@gmail.com)
