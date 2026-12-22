"""Lesson 20: turn fuzzy text into firm facts."""


def supported(value: str, snippet: str, source_text: str) -> bool:
    """A model says it found `value`, and shows the `snippet` it read.

    Trust it only if the snippet is really in the source and the value is really in the snippet.
    """
    raise NotImplementedError


def find_missing(expected: list[str], facts: dict[str, str]) -> list[str]:
    """Return the expected fact names that have no value, in the same order."""
    raise NotImplementedError


def find_conflicts(found: list[tuple[str, str, str]]) -> dict[str, dict[str, list[str]]]:
    """`found` is a list of (name, value, source).

    Return only the names with different values: {name: {value: [sources]}}.
    Values that differ only in spaces or capitals are the same (keep the first spelling).
    """
    raise NotImplementedError
