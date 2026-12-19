# Playwright Python Automation Framework

[![CI/CD](https://github.com/yhtyyar/demoqa-playwright/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/yhtyyar/demoqa-playwright/actions/workflows/tests.yml)
[![Allure Report](https://img.shields.io/badge/Allure_Report-GitHub_Pages-2ea44f?logo=testinglibrary&logoColor=white)](https://yhtyyar.github.io/demoqa-playwright)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://python.org)
[![Playwright](https://img.shields.io/badge/Playwright-1.42-45ba4b?logo=playwright&logoColor=white)](https://playwright.dev/python/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000)](https://github.com/psf/black)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](https://opensource.org/licenses/MIT)

> **QA Automation Portfolio** — enterprise-grade test framework built with Playwright, Python and Docker.  
> **96 tests** (80 UI + 16 API) · **3 browser engines** · **Live Allure Report** · **Full CI/CD pipeline**

**[→ Live Allure Report](https://yhtyyar.github.io/demoqa-playwright)** — interactive test results with trend history, updated on every push to `main`.

---

## What this framework demonstrates

| Practice | Where |
| --- | --- |
| **API + UI layers** | `api/` — Book Store API client on Playwright `APIRequestContext`; responses validated by pydantic schemas (`api/models.py`), so a contract change fails as a schema error, not as a vague UI timeout |
| **Hybrid tests** | `tests/test_book_store.py` — user and data are created via API, checked in UI, and vice versa (delete in UI → verify on backend). UI login runs once in its own test; the rest get the session from API cookies |
| **Isolated test data** | `config/test_data.py` — Faker factories return fresh data per call; API users are created and deleted by the `api_user` fixture |
| **Readable negative cases** | `pytest.mark.parametrize` with ids (`too_short`, `no_digit`, …) for the password policy; every assert carries a message with the actual value |
| **Stability** | Ad and analytics hosts are blocked at network level (`context.route`) before they render; web-first `expect()` instead of sleeps; reruns (`pytest-rerunfailures`) are enabled **only in CI**, and every rerun is listed in the job Summary as flaky instead of being hidden |
| **Debuggable failures** | On failure a screenshot and a Playwright trace are attached to Allure (`npx playwright show-trace trace.zip`) and uploaded as CI artifacts |
| **Reporting** | Allure steps on API calls and preconditions, `environment.properties`, failure categories (site/network, contract violations, product defects, test defects) |
| **Browser coverage** | Chromium, Firefox, WebKit matrix; API suite runs once (engine-independent) |
| **Reproducible runs** | Docker + `gosu` solve UID mismatch on volume mounts — identical behaviour locally and in CI |

Known limits: tests run against the public demoqa.com, so site-side outages are possible; a few short animation waits remain in the Accordion and Check Box page objects.

--- | --- |
| **Browser coverage** | Chromium, Firefox, WebKit in parallel CI matrix — one commit covers all engine families |
| **Stable waits** | Web-first `expect()` assertions and `wait_for`/`expect_event` instead of fixed sleeps; a few short animation waits remain in the Accordion and Check Box page objects. Tests run against the public demoqa.com, so occasional site-side instability is possible |
| **Playwright-specific scenarios** | `dialog` handler for alerts/prompt, `context.expect_page()` for new tabs, nested `frame_locator()` |
| **Reproducible runs** | Docker + `gosu` solve UID mismatch on volume mounts — identical behaviour locally and in CI |
| **Living documentation** | Allure Report auto-deployed to GitHub Pages with per-run history trend |
| **Commit-time quality gate** | `pre-commit` with `black` + `flake8` rejects non-conforming code before it reaches CI |

---

## Architecture

```mermaid
graph TD
    subgraph src["Source"]
        C[config/\nSettings · TestData]
        API[api/\nBook Store client · pydantic schemas]
        P[pages/\nPage Object Model]
        U[utils/\nLogger · Helpers]
        T[tests/\nTest Suites]
    end

    subgraph pipeline["CI/CD — GitHub Actions"]
        L[Lint\nflake8 + black]
        B[Docker Build\ncache GHA]
        S[Smoke\nChromium]
        R[Regression Matrix\nChromium · Firefox · WebKit]
        A[Allure Deploy\nGitHub Pages]
    end

    C & P & U & API --> T
    L --> B --> S --> R --> A
    S --> A
```

### Key design decisions

| Decision | Why |
| --- | --- |
| **Sync Playwright API** | Deterministic execution flow, no `await` chains, easier stack traces |
| **`BasePage` centralises all waits** | Test code describes *what*, never *how long to wait* |
| **Faker for test data** | Unique data per run, no shared state between tests |
| **Docker ENTRYPOINT + gosu** | Safe UID switch on volume mount — eliminates `PermissionError` in CI |
| **`fail-fast: false` in matrix** | One browser failure doesn't hide results from the others |
| **`--clean-alluredir` in pytest.ini** | Stale results from previous runs never pollute the current report |

---

## Test coverage

| Section | Pages covered | Test cases | Highlights |
| --- | --- | --- | --- |
| **Elements** | 8 / 8 | 25+ | Full CRUD on Web Tables, invalid email validation |
| **Forms** | 1 / 1 | 5 | Required-field guard, gender radio, modal assertion |
| **Alerts / Frame / Windows** | 5 / 5 | 16 | `dialog` API, `expect_page()`, nested `frame_locator()` |
| **Widgets** | 3 / 9 | 15 | Accordion, Date Picker, Slider (parametrized) |
| **Book Store API** | Account, BookStore | 16 | Schemas, error codes, auth, collection rules |
| **Book Store API + UI** | Login, Profile | 3 | API-prepared session, cross-layer checks |

---

## Tech stack

| Tool | Role |
| --- | --- |
| **Python 3.11** | Language |
| **Playwright 1.42** | Browser automation (sync API) |
| **pytest 8** | Test runner — fixtures, markers, plugins |
| **allure-pytest** | Rich HTML reports with step-level detail |
| **Faker** | Isolated, randomised test data per test |
| **pydantic** | API response schemas (contract checks) |
| **pytest-rerunfailures** | CI-only reruns with flaky report |
| **Docker + gosu** | Hermetic test environment |
| **flake8 + black** | Static analysis and auto-formatting |
| **pre-commit** | Local quality gate before every commit |
| **GitHub Actions** | CI/CD: lint → build → smoke → regression → Allure Pages |

---

## Quick start

### Docker (recommended)

```bash
git clone git@github.com:yhtyyar/demoqa-playwright.git
cd demoqa-playwright

docker compose run --rm smoke             # P0 smoke tests
docker compose run --rm regression        # full regression, Chromium
docker compose run --rm tests-firefox     # Firefox only
docker compose run --rm tests-webkit      # WebKit only
```

Reports are written to `reports/` on the host.

### Local setup

```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install
cp .env.example .env
```

```bash
pytest -m smoke                           # smoke suite
pytest -m api                             # API only, no browser
pytest                                    # full suite
BROWSER=firefox pytest -m regression     # specific engine
pytest -m smoke && allure serve reports/allure-results  # with live report
```

### Pre-commit hooks

```bash
pre-commit install           # register hooks once
pre-commit run --all-files   # run manually at any time
```

---

## Project structure

```text
demoqa-playwright/
├── .github/workflows/tests.yml        # CI: lint → build → smoke → regression → allure deploy
├── api/
│   ├── bookstore_client.py            # Book Store API client (APIRequestContext)
│   └── models.py                      # pydantic response schemas
├── config/
│   ├── settings.py                    # ENV-driven config (BASE_URL, BROWSER, TIMEOUT)
│   └── test_data.py                   # Faker-generated test data
├── pages/                             # Page Object Model
│   ├── base_page.py                   # All wait/action/assertion primitives
│   ├── main_page.py
│   ├── elements/                      # Text Box, Check Box, Radio, Buttons, Web Tables,
│   │   └── ...                        #   Links, Upload/Download, Dynamic Properties
│   ├── alerts_frame_windows/          # Alerts, Browser Windows, Frames, Modal Dialogs
│   ├── widgets/                       # Accordion, Date Picker, Slider
│   └── book_store/                    # Profile
├── tests/
│   ├── api/test_bookstore_api.py      # API — contract, status codes, error codes
│   ├── test_book_store.py             # API + UI hybrid scenarios
│   ├── test_smoke.py                  # P0 — critical path
│   ├── test_elements.py               # P1 — Elements section (full CRUD)
│   ├── test_elements_extended.py      # P1 — Links API, Upload/Download, Dynamic Properties
│   ├── test_alerts_frames_windows.py  # P1 — dialog/iframe/new-tab/modal
│   ├── test_widgets.py                # P2 — Accordion, Date Picker, Slider
│   └── test_forms.py                  # P1 — Practice Form
├── utils/
│   ├── helpers.py
│   └── logger.py
├── conftest.py                        # Fixtures: browser → context → page, API client, failure artifacts
├── pytest.ini                         # Markers + alluredir
├── pyproject.toml                     # black config (line-length = 120)
├── setup.cfg                          # flake8 config
├── .pre-commit-config.yaml            # black + flake8 + trailing-whitespace
├── Dockerfile                         # mcr.microsoft.com/playwright/python + gosu
├── docker-compose.yml                 # smoke / regression / per-browser services
└── entrypoint.sh                      # UID fix + gosu exec
```

---

## CI/CD triggers

| Event | Pipeline |
| --- | --- |
| **Push** `main` / `develop` | Lint → Build → Smoke + API (+ UI Regression matrix and Allure Deploy on `main`) |
| **Pull Request** → `main` | Lint → Build → Smoke + API → JUnit comment |
| **Nightly** `02:00 UTC` | Full pipeline + 3-browser Regression |
| **Manual dispatch** | Selectable test marker |

---

## Docs

- [Style Guide](docs/STYLE_GUIDE.md)
- [Contributing](docs/CONTRIBUTING.md)
- [Test Plan](docs/test_plan.md)
- [Test Cases](docs/test_cases.md)
- [Bug Report Template](docs/bug_report_template.md)

---

## Author

**Ykhtyar Kadyrov** — QA Automation Engineer  
[GitHub](https://github.com/yhtyyar) · [Email](mailto:kadyrow1506@gmail.com)
