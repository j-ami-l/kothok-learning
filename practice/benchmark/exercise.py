"""Lesson 29: a fixed exam for the answer engine."""


def contains_answer(reply: str, expected: list[str]) -> bool:
    """True if the reply has every expected piece. Bangla digits count as English digits."""
    raise NotImplementedError


def accuracy_by(results: list[dict[str, object]], field: str) -> dict[str, float]:
    """Each result has "passed": bool. Group by results[field], return percent passed, one decimal.

    One total number hides problems: 90% may mean English 100% and Bangla 80%.
    """
    raise NotImplementedError


def got_worse(old: dict[str, bool], new: dict[str, bool]) -> list[str]:
    """Return the question ids that passed before and do not pass now, sorted.

    A question missing from the new run counts as not passed.
    """
    raise NotImplementedError
