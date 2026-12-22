# Руководство по стилю кода — DemoQA Automation

## 1. Общие принципы

- **Язык кода:** Python 3.11+
- **Язык комментариев и документации:** русский
- **Форматирование и линтинг:** `ruff format` и `ruff check` (длина строки — 120), типы — `mypy` (strict)
- **Именование файлов:** `snake_case.py`

## 2. Именование

| Элемент            | Стиль            | Пример                       |
|--------------------|------------------|------------------------------|
| Модули / файлы     | `snake_case`     | `text_box_page.py`           |
| Классы             | `PascalCase`     | `TextBoxPage`                |
| Методы / функции   | `snake_case`     | `fill_form()`                |
| Константы          | `UPPER_SNAKE`    | `BASE_URL`                   |
| Локаторы (CSS/XPath)| `UPPER_SNAKE`   | `INPUT_FULL_NAME`            |
| Фикстуры pytest    | `snake_case`     | `def page(browser):`         |
| Тестовые классы    | `Test` + `PascalCase` | `TestTextBox`           |
| Тестовые методы    | `test_` + `snake_case` | `test_submit_valid_data` |

## 3. Структура Page Object

```python
"""Краткое описание страницы."""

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

### Правила Page Object
- `BasePage` даёт только `page`, `path` и `open()`; `__init__` и `open()` в наследнике не нужны
  (`open()` переопределяют, только если странице нужно дождаться своего элемента).
- Page Object хранит **локаторы и сценарии**, а проверки делает тест через `expect(locator)`:
  `expect` ждёт сам, а методы «получить текст / видим ли элемент» возвращают снимок DOM и дают гонки.
- Локаторы — по приоритету: `get_by_role` → `get_by_label` / `get_by_placeholder` / `get_by_text` → `#id` →
  CSS. XPath и `nth-child` — только когда иначе нельзя, с комментарием почему.
- JS через `page.evaluate` — в исключительных случаях; клики и ввод — только через действия Playwright
  (без `force=True` и `dispatch_event`: они обходят проверки доступности, ради которых Playwright нужен).

## 4. Структура теста

```python
@pytest.mark.smoke
def test_descriptive_name(self, page: Page) -> None:
    """TC-XXX: Описание тест-кейса."""
    page_object = PageObject(page).open()

    page_object.perform_action()

    expect(page_object.output).to_have_text("Ожидаемый текст")
```

### Правила тестов
- Каждый тест — независимый и идемпотентный; данные — из фабрик `TestData`, файлы — из `tmp_path`
- Структура: **Arrange → Act → Assert**
- Ожидаемый текст — точный (`to_have_text`, `EXPECTED_MESSAGES`), а не «непусто»; без `if` и циклов в теле теста
- Отрицательные проверки — `to_be_hidden()` / `to_have_count(0)`: они сразу проходят, когда элемента нет
- Одинаковые сценарии — `@pytest.mark.parametrize` с понятными `ids`
- Маркировка: `smoke` (критический путь), `regression`, `ui`, `slow`, `api`; незарегистрированный маркер — ошибка
- Allure: `pytestmark = allure.feature(...)` в модуле, `allure.story(...)` на классе

## 5. Импорты

Порядок (по PEP 8):
1. Стандартная библиотека
2. Сторонние пакеты
3. Локальные модули

```python
import os
from pathlib import Path

import pytest
from playwright.sync_api import Page

from pages.base_page import BasePage
from config.settings import Settings
```

## 6. Docstrings

- Публичные классы — обязательно; методы — если имя не объясняет поведение
- Формат: Google-style

```python
def fill_form(self, name: str, email: str) -> Self:
    """Заполнить форму.

    Args:
        name: Полное имя пользователя.
        email: Email пользователя.
    """
```

## 7. Type Hints

- Обязательны для всех публичных методов
- Возвращаемый тип `-> Self` для method chaining
- Современный синтаксис: `str | None`, `list[str]`

## 8. Обработка ожиданий

- **Запрещено:** `time.sleep()`, `page.wait_for_timeout()`, `wait_for_load_state("networkidle")`
- **Рекомендуется:** `expect()` и автоожидание действий Playwright
- Таймаут по умолчанию задан в `Settings` и фикстурах; своя задержка страницы (5 с) — именованной константой

## 9. Git-коммиты

### Формат:
```
<тип>(<область>): <описание>
```

### Типы:
| Тип        | Назначение                          |
|------------|-------------------------------------|
| `feat`     | Новая функциональность              |
| `fix`      | Исправление бага                    |
| `docs`     | Документация                        |
| `style`    | Форматирование (без изменения логики)|
| `refactor` | Рефакторинг                         |
| `test`     | Добавление / изменение тестов       |
| `chore`    | Обслуживание, зависимости, CI       |

### Примеры:
```
feat(pages): add PracticeFormPage
test(elements): assert exact result texts in Text Box
docs(project): update the test plan
fix(conftest): attach the trace when a test fails
chore(deps): bump playwright to 1.66.1
```

### Правила:
- Описание на английском языке, в повелительном наклонении (`add`, `fix`, `replace`)
- Тело коммита объясняет, зачем изменение, а не что изменено
- Без точки в конце
- Максимум 72 символа в первой строке

## 10. Ветвление Git

| Ветка           | Назначение              |
|-----------------|-------------------------|
| `main`          | Стабильная версия       |
| `feature/<имя>` | Новая функциональность  |
| `fix/<имя>`     | Исправление             |
