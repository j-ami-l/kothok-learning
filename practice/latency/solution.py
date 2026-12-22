"""Lesson 26: measure before you make it faster."""

import math


def percentile(times: list[float], pct: int) -> float:
    """Nearest-rank percentile: sort, then take item number ceil(pct / 100 * n), counting from 1."""
    ordered = sorted(times)
    return ordered[max(1, math.ceil(pct / 100 * len(ordered))) - 1]


def total_time(steps: list[float | list[float]]) -> float:
    """Add the steps. A step that is a list runs in parallel, so only its slowest part counts.

    [300, [40, 90], 10] -> 300 + 90 + 10 = 400
    """
    return sum(max(step) if isinstance(step, list) else step for step in steps)


def over_budget(measured: dict[str, float], budget: dict[str, float]) -> list[tuple[str, float]]:
    """Return (step, how many ms too slow), the worst first. Leave out steps inside the budget.

    A measured step that has no budget counts as budget 0: nobody planned it.
    """
    late = [(step, ms - budget.get(step, 0)) for step, ms in measured.items() if ms > budget.get(step, 0)]
    return sorted(late, key=lambda item: -item[1])
