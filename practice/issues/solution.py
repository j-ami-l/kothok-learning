"""Lesson 05: Kothok's real tasks and what they wait for."""

import json
from pathlib import Path

TASKS: dict[str, list[str]] = json.loads(Path(__file__).with_name("tasks.json").read_text())
"""Task -> the tasks that must be finished first. Example: "F0-3": ["F0-2"]"""


def can_start(done: set[str], tasks: dict[str, list[str]]) -> list[str]:
    """Return the unfinished tasks whose needed tasks are all done, sorted by name."""
    return sorted(t for t, needs in tasks.items() if t not in done and set(needs) <= done)


def build_order(tasks: dict[str, list[str]]) -> list[str]:
    """Return all tasks in an order that is always allowed.

    Raise ValueError if tasks wait for each other in a circle.
    """
    order: list[str] = []
    while len(order) < len(tasks):
        ready = can_start(set(order), tasks)
        if not ready:
            raise ValueError("tasks wait for each other in a circle")
        order.extend(ready)
    return order


def longest_chain(tasks: dict[str, list[str]]) -> list[str]:
    """Return the longest line of tasks that must be done one after another.

    This is the "critical path": more people cannot make it shorter.
    """
    best: dict[str, list[str]] = {}
    for task in build_order(tasks):
        before = max((best[n] for n in tasks[task]), key=len, default=[])
        best[task] = [*before, task]
    return max(best.values(), key=len)
