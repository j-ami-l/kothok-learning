"""Lesson 22: find the right text by letters and by meaning."""

import math


def similarity(a: list[float], b: list[float]) -> float:
    """Cosine similarity: (a · b) / (length of a * length of b). Return 0.0 if one is all zeros."""
    lengths = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return sum(x * y for x, y in zip(a, b)) / lengths if lengths else 0.0


def letter_match(a: str, b: str) -> float:
    """Shared 3-letter pieces / all different 3-letter pieces. "cat" has one piece, "cats" has two.

    Return 0.0 if there are no pieces. (pg_trgm does almost the same.)
    """
    one = {a[i : i + 3] for i in range(len(a) - 2)}
    two = {b[i : i + 3] for i in range(len(b) - 2)}
    return len(one & two) / len(one | two) if one | two else 0.0


def rrf(lists: list[list[str]], k: int = 60) -> list[str]:
    """Join ranked lists. Each item gets 1 / (k + rank) from every list it is in; ranks start at 1.

    Return the items, best first. For equal scores sort by name.
    """
    scores: dict[str, float] = {}
    for ranked in lists:
        for rank, item in enumerate(ranked, start=1):
            scores[item] = scores.get(item, 0.0) + 1 / (k + rank)
    return sorted(scores, key=lambda item: (-scores[item], item))
