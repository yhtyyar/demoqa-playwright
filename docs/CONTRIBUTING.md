# Contributing guide

## Getting started

### Option A: Docker (recommended)

1. Clone the repository:

   ```bash
   git clone git@github.com:yhtyyar/demoqa-playwright.git
   cd demoqa-playwright
   ```

2. Run the tests with Docker Compose:

   ```bash
   docker compose run --rm smoke
   ```

### Option B: Local setup

1. Clone the repository:

   ```bash
   git clone git@github.com:yhtyyar/demoqa-playwright.git
   cd demoqa-playwright
   ```

2. Create a virtual environment:

   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   venv\Scripts\activate     # Windows
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements-dev.txt   # runtime + ruff, mypy, pre-commit
   playwright install chromium           # firefox and webkit — as needed
   pre-commit install
   ```

4. Copy `.env.example` to `.env` and adjust the variables:

   ```bash
   cp .env.example .env
   ```

## Running tests

### With Docker Compose

```bash
# Smoke tests
docker compose run --rm smoke

# The whole UI on Chromium
docker compose run --rm tests-chromium

# A specific browser
docker compose run --rm tests-firefox
```

### Locally

```bash
# Smoke tests
pytest -m smoke

# All tests
pytest

# In parallel and on another browser
BROWSER=firefox pytest -m "not api" -n 2 --dist loadfile

# Allure report locally (needs the Allure CLI)
allure serve reports/allure-results

# Headed mode (with the browser GUI)
HEADLESS=false pytest
```

## Before committing

1. Make sure the smoke tests pass (`docker compose run --rm smoke` or `pytest -m smoke`)
2. `ruff check . && ruff format --check . && mypy` (CI runs all three; pre-commit runs only `ruff`, so run `mypy` yourself)
3. Follow the [style guide](STYLE_GUIDE.md)
4. Use the commit format: `<type>(<scope>): <description>`

## Adding a new Page Object

1. Create a file in `pages/` or one of its subpackages
2. Inherit from `BasePage` and set `path`
3. Describe locators as properties (`get_by_role` etc.) and page scenarios; assertions go in the test via `expect`
4. Add tests in `tests/`

## Adding new tests

1. Create a method in the matching test class
2. Add a marker (`@pytest.mark.smoke` / `regression` / `ui`)
3. Follow the Arrange → Act → Assert structure
4. Write assert messages in English
