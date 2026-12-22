"""Страница Check Box — дерево чекбоксов (rc-tree)."""

import re
from typing import Self

from playwright.sync_api import Locator, expect

from pages.base_page import BasePage


class CheckBoxPage(BasePage):
    """https://demoqa.com/checkbox.

    Дерево размечено ролями ARIA: узел — `treeitem` (с `aria-expanded`), чекбокс —
    `checkbox` с подписью `Select <имя>` и состоянием `aria-checked`.
    """

    path = "/checkbox"

    def open(self) -> Self:
        super().open()
        expect(self.page.get_by_role("tree")).to_be_visible()
        return self

    def node(self, name: str) -> Locator:
        """Узел дерева по имени (`rc-tree` кладёт узлы плоским списком, текст узла — только его имя)."""
        return self.page.get_by_role("treeitem").filter(has=self.page.locator(".rc-tree-title", has_text=_exact(name)))

    def checkbox(self, name: str) -> Locator:
        return self.page.get_by_role("checkbox", name=f"Select {name}")

    @property
    def selected(self) -> Locator:
        """Имена выбранных элементов в блоке результата."""
        return self.page.locator("#result .text-success")

    def toggle(self, name: str) -> Self:
        """Раскрыть или свернуть узел и дождаться смены `aria-expanded`."""
        node = self.node(name)
        was_expanded = node.get_attribute("aria-expanded") == "true"
        node.locator(".rc-tree-switcher").click()
        expect(node).to_have_attribute("aria-expanded", "false" if was_expanded else "true")
        return self

    def expand_all(self) -> Self:
        """Раскрыть все узлы: пока есть свёрнутый, раскрыть первый (дети появляются по ходу)."""
        closed = self.page.locator(".rc-tree-treenode:has(.rc-tree-switcher_close)")
        while closed.count():
            self.toggle(closed.first.locator(".rc-tree-title").inner_text())
        return self

    def check(self, name: str) -> Self:
        self.checkbox(name).click()
        return self


def _exact(name: str) -> re.Pattern[str]:
    return re.compile(f"^{re.escape(name)}$")
