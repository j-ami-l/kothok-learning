"""Lesson 28: answer fast, but never wrong."""

import hashlib


def cache_key(workspace: str, release: int, question: str) -> str:
    """Return `ans:<workspace>:<release>:<sha256 hex>`.

    Hash the question after casefold() and after making every run of spaces one space.
    """
    raise NotImplementedError


def fact_answer(question: str, facts: dict[str, str]) -> str | None:
    """Return the value when every word of a fact's name is in the question, else None.

    If several facts match, the one with the most words wins. Two with equally many words -> None.
    """
    raise NotImplementedError


def clear_winner(scores: list[float], ratio: float = 1.5) -> bool:
    """`scores` are sorted, best first. Is the best at least `ratio` times the second?

    Then reranking is not needed and we save up to 120 ms. One result wins, zero results do not.
    """
    raise NotImplementedError
