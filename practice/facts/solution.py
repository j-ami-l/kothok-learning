"""Lesson 20: turn fuzzy text into firm facts."""


def supported(value: str, snippet: str, source_text: str) -> bool:
    """A model says it found `value`, and shows the `snippet` it read.

    Trust it only if the snippet is really in the source and the value is really in the snippet.
    """
    return bool(value) and snippet in source_text and value in snippet


def find_missing(expected: list[str], facts: dict[str, str]) -> list[str]:
    """Return the expected fact names that have no value, in the same order."""
    return [name for name in expected if not facts.get(name)]


def find_conflicts(found: list[tuple[str, str, str]]) -> dict[str, dict[str, list[str]]]:
    """`found` is a list of (name, value, source).

    Return only the names with different values: {name: {value: [sources]}}.
    Values that differ only in spaces or capitals are the same (keep the first spelling).
    """
    values: dict[str, dict[str, tuple[str, list[str]]]] = {}
    for name, value, source in found:
        key = " ".join(value.casefold().split())
        values.setdefault(name, {}).setdefault(key, (value, []))[1].append(source)
    return {n: {first: src for first, src in same.values()} for n, same in values.items() if len(same) > 1}
