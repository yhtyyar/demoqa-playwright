# Test plan: DemoQA test automation

## 1. Introduction

### 1.1 Goal

Build an automated testing framework for <https://demoqa.com/> with Playwright + Python + pytest.

### 1.2 Scope

- **Elements:** Text Box, Check Box, Radio Button, Web Tables, Buttons, Links, Broken Links - Images, Upload and Download, Dynamic Properties
- **Forms:** Practice Form (all fields, negative validation)
- **Alerts, Frame & Windows:** Alerts, Browser Windows, Frames, Nested Frames, Modal Dialogs
- **Widgets:** Accordian, Auto Complete, Date Picker, Menu, Progress Bar, Slider, Tabs, Tool Tips
- **Interactions:** Droppable, Sortable
- **Network:** the real Book Store catalogue request and mocked responses (empty, 500)
- **Book Store:** API contract tests (pydantic) including user-book changes, `/Authorized` and access to other users' data; hybrid API + UI scenarios; catalogue UI, login and logout
- **Accessibility:** axe-core critical and serious violations of Practice Form, Text Box, Web Tables, Login and Book Store against a reviewed baseline (`tests/a11y_baseline.json`, Chromium)
- **Not automated:** Resizable, Selectable, Dragabble, Select Menu, Book Store registration (`/register`)

Known demoqa defects found while automating are kept as strict `xfail` tests with the observed behaviour in the reason;
the list with steps is in [KNOWN_DEFECTS.md](KNOWN_DEFECTS.md).

### 1.3 Out of scope

- Performance and load testing
- Security testing (beyond basic checks)
- Mobile testing

## 2. Test approach

### 2.1 Test types

| Type       | Description             | Priority |
|------------|-------------------------|----------|
| Smoke      | Critical functionality  | P0       |
| Regression | Core functionality      | P1       |
| UI/UX      | Element validation      | P2       |
| Accessibility | No new or silently fixed axe-core violations (`a11y` marker) | P2 |

### 2.2 Patterns

- **Page Object Model (POM)** — encapsulates page logic
- **Data-driven testing** — parametrisation and Faker-generated data
- **Fixture-based** — state management through pytest fixtures

## 3. Environment

### 3.1 Requirements

- Python 3.11+ (CI runs 3.12)
- Playwright 1.66, pytest 9
- allure-pytest (reports), pytest-xdist (parallel runs), pytest-rerunfailures (CI-only reruns of infrastructure errors)
- ruff and mypy (code quality)

### 3.2 Cross-browser testing

Tests run on 3 Playwright engines that cover all major browsers:

| Engine | Env `BROWSER` | Browsers covered                              |
|--------|---------------|-----------------------------------------------|
| Blink  | `chromium`    | Google Chrome, Yandex Browser, Microsoft Edge |
| Gecko  | `firefox`     | Mozilla Firefox                               |
| WebKit | `webkit`      | Safari (macOS, iOS)                           |

- **Pull request, main, manual run:** the whole UI on Chromium, Firefox and WebKit; API once, without a browser
- **BROWSER_CHANNEL:** runs a real Chrome (`chrome`) or Edge (`msedge`)

### 3.3 Containerisation

- **Docker:** an image based on `mcr.microsoft.com/playwright/python:v1.66.1-noble`
- **Docker Compose:** smoke and api services, plus one per engine
- **Isolation:** tests run as an unprivileged user
- **Reports:** mounted to the host through a volume

### 3.4 CI/CD

- **GitHub Actions:** lint (ruff, mypy) → API and UI (browser matrix) → publishing of results and the Allure report
- **Pull request:** lint, image build, API, the whole UI on all three engines
- **Push to main:** the same checks and the Allure publish
- **Manual run:** the same checks; the `marker` input sets the marker expression; the Allure report is not published
- **Artifacts:** JUnit XML, screenshots and traces of failed tests (14 days)
- **Allure report:** `gh-pages` branch → GitHub Pages (results of all browsers in one report)

## 4. Entry / exit criteria

### 4.1 Entry criteria

- A stable version of the site is available
- The test environment is configured
- Dependencies are installed

### 4.2 Exit criteria

- Smoke tests: 100% pass
- Regression tests: ≥95% pass
- Critical bugs are documented

## 5. Risks

| Risk                    | Likelihood | Mitigation                                    |
|-------------------------|------------|-----------------------------------------------|
| Selector changes        | Medium     | Role locators and ARIA, auto-waiting          |
| Title/text changes      | Medium     | Check the URL and elements, not the title     |
| CAPTCHA                 | Low        | Excluded from automation                      |
| Network instability     | Medium     | `SiteUnavailableError` on a blank page; CI reruns only infrastructure errors, each rerun visible in the Summary |
| Ad banners              | High       | Hosts blocked in `context.route`, containers hidden by an init script |

## 6. Metrics (targets)

- **Coverage:** ≥80% of critical functionality
- **Run time:** ≤10 minutes (full suite)
- **Stability:** ≤5% flaky tests
