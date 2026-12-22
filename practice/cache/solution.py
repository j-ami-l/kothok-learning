"""Lesson 28: answer fast, but never wrong."""

import hashlib


def cache_key(workspace: str, release: int, question: str) -> str:
    """Return `ans:<workspace>:<release>:<sha256 hex>`.

    Hash the question after casefold() and after making every run of spaces one space.
    """
    normal = " ".join(question.casefold().split())
    return f"ans:{workspace}:{release}:{hashlib.sha256(normal.encode()).hexdigest()}"


def fact_answer(question: str, facts: dict[str, str]) -> str | None:
    """Return the value when every word of a fact's name is in the question, else None.

    If several facts match, the one with the most words wins. Two with equally many words -> None.
    """
    asked = question.casefold().replace("?", " ").split()
    found = [(len(name.split()), value) for name, value in facts.items() if all(w in asked for w in name.casefold().split())]
    if not found:
        return None
    most = max(size for size, _ in found)
    values = [value for size, value in found if size == most]
    return values[0] if len(values) == 1 else None


def clear_winner(scores: list[float], ratio: float = 1.5) -> bool:
    """`scores` are sorted, best first. Is the best at least `ratio` times the second?

    Then reranking is not needed and we save up to 120 ms. One result wins, zero results do not.
    """
    if not scores:
        return False
    return len(scores) == 1 or scores[0] >= ratio * scores[1]
