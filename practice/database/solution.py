"""Guides 06 and 07: SQL that is right and quick. Uses SQLite, which is part of Python."""

import sqlite3


def pages_per_source(db: sqlite3.Connection, shop: str) -> list[tuple[str, int]]:
    return db.execute(
        "SELECT s.title, count(p.id) FROM source s LEFT JOIN page p ON p.source_id = s.id"
        " WHERE s.shop = ? GROUP BY s.id ORDER BY s.title", (shop,),
    ).fetchall()


def add_index(db: sqlite3.Connection) -> None:
    db.execute("CREATE INDEX source_shop_title ON source (shop, title)")


def publish(db: sqlite3.Connection, shop: str, number: int) -> None:
    with db:  # commit at the end, roll back on an error
        db.execute("UPDATE version SET status = 'retired' WHERE shop = ? AND status = 'live'", (shop,))
        done = db.execute("UPDATE version SET status = 'live' WHERE shop = ? AND number = ?", (shop, number))
        if done.rowcount == 0:
            raise LookupError(f"{shop} has no version {number}")
