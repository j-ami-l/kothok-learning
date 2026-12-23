"""Guides 06 and 07: SQL that is right and quick. Uses SQLite, which is part of Python.

Tables: source(id, shop, title), page(id, source_id, body), version(id, shop, number, status)
"""

import sqlite3


def pages_per_source(db: sqlite3.Connection, shop: str) -> list[tuple[str, int]]:
    """Return (title, number of pages) for every source of the shop, sorted by title.

    Use ONE query. A source without pages must appear with 0.
    """
    raise NotImplementedError


def add_index(db: sqlite3.Connection) -> None:
    """Create one index that helps this query, and also gives its rows in order:

    SELECT id FROM source WHERE shop = ? ORDER BY title
    """
    raise NotImplementedError


def publish(db: sqlite3.Connection, shop: str, number: int) -> None:
    """Make this version 'live', and the old live version 'retired'.

    Both or nothing: if the shop has no such version, raise LookupError and change nothing.
    """
    raise NotImplementedError
