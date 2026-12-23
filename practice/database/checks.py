import sqlite3


def shop_db():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE source (id INTEGER PRIMARY KEY, shop TEXT, title TEXT);
        CREATE TABLE page (id INTEGER PRIMARY KEY, source_id INT, body TEXT);
        CREATE TABLE version (id INTEGER PRIMARY KEY, shop TEXT, number INT, status TEXT);
        INSERT INTO source VALUES (1, 'red', 'Menu'), (2, 'red', 'Empty'), (3, 'blue', 'Secret');
        INSERT INTO page (source_id, body) VALUES (1, 'a'), (1, 'b'), (3, 'c');
        INSERT INTO version (shop, number, status) VALUES ('red', 1, 'live'), ('red', 2, 'draft'), ('blue', 1, 'live');
    """)
    return db


def check_pages_per_source(m):
    db, queries = shop_db(), []
    db.set_trace_callback(queries.append)
    got = m.pages_per_source(db, "red")
    assert got == [("Empty", 0), ("Menu", 2)], f"got {got}"
    assert len(queries) == 1, f"{len(queries)} queries, one is enough"


def check_add_index(m):
    db = shop_db()
    m.add_index(db)
    plan = " ".join(r[3] for r in db.execute("EXPLAIN QUERY PLAN SELECT id FROM source WHERE shop = 'red' ORDER BY title"))
    assert "INDEX" in plan, f"still reads the whole table: {plan}"
    assert "TEMP B-TREE" not in plan, "found by index, but still sorts afterwards"


def check_publish(m):
    db = shop_db()
    live = lambda: db.execute("SELECT shop, number FROM version WHERE status = 'live' ORDER BY shop").fetchall()
    m.publish(db, "red", 2)
    assert live() == [("blue", 1), ("red", 2)], f"live now: {live()}"
    try:
        m.publish(db, "red", 99)
    except LookupError:
        pass
    else:
        raise AssertionError("version 99 does not exist: raise LookupError")
    assert live() == [("blue", 1), ("red", 2)], "after an error the old version must still be live"
