"""Tests of the Interactions section: Droppable and Sortable."""

import re

import allure
import pytest
from playwright.sync_api import Locator, Page, expect

from pages.interactions.droppable_page import DroppablePage
from pages.interactions.sortable_page import SortablePage

pytestmark = allure.feature("Interactions")

DROPPED = "Dropped!"
HIGHLIGHTED = re.compile(r"\bui-state-highlight\b")


def assert_center_inside(element: Locator, area: Locator) -> None:
    """The centre of `element` lies within `area`; both boxes are read after the action, at the same scroll."""
    box, bounds = element.bounding_box(), area.bounding_box()
    assert box, f"The element is not rendered: {element}"
    assert bounds, f"The area is not rendered: {area}"
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    assert bounds["x"] <= x <= bounds["x"] + bounds["width"], f"Element {box} is not over {bounds}"
    assert bounds["y"] <= y <= bounds["y"] + bounds["height"], f"Element {box} is not over {bounds}"


@allure.story("Droppable")
class TestDroppable:
    @pytest.mark.smoke
    def test_dropped_element_is_accepted_by_target(self, page: Page) -> None:
        droppable = DroppablePage(page).open()
        simple = droppable.open_tab("Simple")
        target = simple.locator("#droppable")

        simple.get_by_text("Drag Me").drag_to(target)

        expect(target).to_have_text(DROPPED)
        expect(target).to_have_class(HIGHLIGHTED)

    @pytest.mark.regression
    def test_unacceptable_element_is_rejected(self, page: Page) -> None:
        droppable = DroppablePage(page).open()
        accept = droppable.open_tab("Accept")
        target = droppable.accept_target(accept)
        draggable = accept.get_by_text("Not Acceptable")

        draggable.drag_to(target)

        # Positive control: the element really is over the target, so this is a rejection and not a dead drag.
        assert_center_inside(draggable, target)
        expect(target).to_have_text("Drop here")
        expect(target).not_to_have_class(HIGHLIGHTED)

    @pytest.mark.regression
    def test_acceptable_element_is_accepted(self, page: Page) -> None:
        droppable = DroppablePage(page).open()
        accept = droppable.open_tab("Accept")
        target = droppable.accept_target(accept)

        accept.get_by_text("Acceptable", exact=True).drag_to(target)

        expect(target).to_have_text(DROPPED)
        expect(target).to_have_class(HIGHLIGHTED)

    # The greedy case failed once on WebKit in CI (run 51440550653, 23.12.2026): after the drag the inner box
    # still read "Inner droppable (greedy)", although it had the `ui-droppable` class by then. The cause is not
    # established, and nothing here has been changed for it.
    @pytest.mark.regression
    @pytest.mark.parametrize(
        ("outer_id", "inner_id", "outer_text"),
        [
            ("notGreedyDropBox", "notGreedyInnerDropBox", DROPPED),
            ("greedyDropBox", "greedyDropBoxInner", "Outer droppable"),
        ],
        ids=["not_greedy_outer_also_receives_drop", "greedy_inner_stops_propagation"],
    )
    def test_drop_on_nested_target_propagates_only_if_not_greedy(
        self, page: Page, outer_id: str, inner_id: str, outer_text: str
    ) -> None:
        propagation = DroppablePage(page).open().open_tab("Prevent Propogation")  # sic: the site's own spelling
        outer_title = propagation.locator(f"#{outer_id}").locator(":scope > p")

        propagation.locator("#dragBox").drag_to(propagation.locator(f"#{inner_id}"))

        expect(propagation.locator(f"#{inner_id}")).to_have_text(DROPPED)
        expect(outer_title).to_have_text(outer_text)

    @pytest.mark.regression
    def test_revertable_element_returns_to_its_place(self, page: Page) -> None:
        revert = DroppablePage(page).open().open_tab("Revert Draggable")
        draggable = revert.get_by_text("Will Revert", exact=True)

        draggable.drag_to(revert.locator("#droppable"))

        # The drop is registered first: without it the unchanged position would also look like a revert.
        expect(revert.locator("#droppable")).to_have_text(DROPPED)
        expect(draggable).to_have_css("left", "0px")

    @pytest.mark.regression
    def test_not_revertable_element_stays_where_dropped(self, page: Page) -> None:
        revert = DroppablePage(page).open().open_tab("Revert Draggable")
        draggable = revert.get_by_text("Not Revert", exact=True)

        draggable.drag_to(revert.locator("#droppable"))

        expect(revert.locator("#droppable")).to_have_text(DROPPED)
        expect(draggable).not_to_have_css("left", "0px")


@allure.story("Sortable")
class TestSortable:
    @pytest.mark.regression
    def test_list_item_dragged_up_moves_before_target(self, page: Page) -> None:
        items = SortablePage(page).open().open_tab("List")

        items.filter(has_text="Six").drag_to(items.filter(has_text="Two"))

        expect(items).to_have_text(["One", "Six", "Two", "Three", "Four", "Five"])

    @pytest.mark.regression
    def test_list_item_dragged_down_moves_after_target(self, page: Page) -> None:
        items = SortablePage(page).open().open_tab("List")

        # The lower half of the target: react-dnd swaps only after the pointer crosses the target's middle.
        items.filter(has_text="One").drag_to(items.filter(has_text="Four"), target_position={"x": 20, "y": 30})

        expect(items).to_have_text(["Two", "Three", "Four", "One", "Five", "Six"])

    @pytest.mark.regression
    def test_grid_item_moves_to_the_start(self, page: Page) -> None:
        items = SortablePage(page).open().open_tab("Grid")

        items.filter(has_text="Nine").drag_to(items.filter(has_text="One"))

        expect(items).to_have_text(["Nine", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight"])
