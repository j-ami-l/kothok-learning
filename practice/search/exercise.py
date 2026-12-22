"""Lesson 22: find the right text by letters and by meaning."""

import math


def similarity(a: list[float], b: list[float]) -> float:
    """Cosine similarity: (a · b) / (length of a * length of b). Return 0.0 if one is all zeros."""
    raise NotImplementedError


def letter_match(a: str, b: str) -> float:
    """Shared 3-letter pieces / all different 3-letter pieces. "cat" has one piece, "cats" has two.

    Return 0.0 if there are no pieces. (pg_trgm does almost the same.)
    """
    raise NotImplementedError


def rrf(lists: list[list[str]], k: int = 60) -> list[str]:
    """Join ranked lists. Each item gets 1 / (k + rank) from every list it is in; ranks start at 1.

    Return the items, best first. For equal scores sort by name.
    """
    raise NotImplementedError
