"""Lesson 21: the tested knowledge is exactly the live knowledge."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Row:
    name: str
    value: str
    release_from: int
    release_to: int | None = None


def valid_in(row: Row, release: int) -> bool:
    """A row is valid when release_from <= release, and release_to is empty or bigger."""
    raise NotImplementedError


def knowledge(rows: list[Row], release: int) -> dict[str, str]:
    """Return {name: value} as an agent pinned to this release sees it."""
    raise NotImplementedError


def approve_change(rows: list[Row], name: str, value: str | None, new_release: int) -> list[Row]:
    """Return new rows after a change. Never edit a value: end the old row and add a new one.

    value=None means the fact is not true any more, so nothing new is added.
    """
    raise NotImplementedError
