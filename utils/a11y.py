"""Comparison of axe-core results with the reviewed baseline of known violations."""

from typing import Any

BLOCKING_IMPACTS = frozenset({"critical", "serious"})


def blocking_counts(violations: list[dict[str, Any]]) -> dict[str, int]:
    """Critical and serious violations as `rule id -> number of affected elements`."""
    return {v["id"]: len(v["nodes"]) for v in violations if v["impact"] in BLOCKING_IMPACTS}


def diff_with_baseline(actual: dict[str, int], baseline: dict[str, int]) -> list[str]:
    """Every difference from the baseline, in both directions.

    Growth is a new defect. A decrease means the baseline is stale: left as is, it would let the defect
    come back unnoticed.
    """
    problems = []
    for rule in sorted(actual.keys() | baseline.keys()):
        now, known = actual.get(rule, 0), baseline.get(rule, 0)
        if now > known:
            problems.append(f"NEW: {rule} on {now} element(s), baseline allows {known}")
        elif now < known:
            problems.append(f"GONE: {rule} on {now} element(s), baseline expects {known}: update the baseline")
    return problems
