"""Check Box page: a tree of checkboxes (rc-tree)."""

import re
from typing import Self

from playwright.sync_api import Locator, expect

from pages.base_page import BasePage


class CheckBoxPage(BasePage):
    """https://demoqa.com/checkbox.

    The tree is marked up with ARIA roles: a node is a `treeitem` (with `aria-expanded`), a checkbox is a
    `checkbox` labelled `Select <name>` with the `aria-checked` state.
    """

    path = "/checkbox"

    def open(self) -> Self:
        super().open()
        expect(self.page.get_by_role("tree")).to_be_visible()
        return self

    def node(self, name: str) -> Locator:
        """A tree node by name (`rc-tree` renders nodes as a flat list, a node's text is only its name)."""
        return self.page.get_by_role("treeitem").filter(has=self.page.locator(".rc-tree-title", has_text=_exact(name)))

    def checkbox(self, name: str) -> Locator:
        return self.page.get_by_role("checkbox", name=f"Select {name}")

    @property
    def selected(self) -> Locator:
        """Names of the selected items in the result block."""
        return self.page.locator("#result .text-success")

    def toggle(self, name: str) -> Self:
        """Expand or collapse a node and wait for `aria-expanded` to change."""
        node = self.node(name)
        was_expanded = node.get_attribute("aria-expanded") == "true"
        node.locator(".rc-tree-switcher").click()
        expect(node).to_have_attribute("aria-expanded", "false" if was_expanded else "true")
        return self

    def expand_all(self) -> Self:
        """Expand all nodes: while a collapsed one exists, expand the first (children appear as it goes)."""
        closed = self.page.locator(".rc-tree-treenode:has(.rc-tree-switcher_close)")
        while closed.count():
            self.toggle(closed.first.locator(".rc-tree-title").inner_text())
        return self

    def check(self, name: str) -> Self:
        self.checkbox(name).click()
        return self


def _exact(name: str) -> re.Pattern[str]:
    return re.compile(f"^{re.escape(name)}$")
