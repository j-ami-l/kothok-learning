# Guide 6: PostgreSQL and SQL, zero to deep

**For:** beginners, no SQL needed · **Kind:** measured on this laptop, 2026-12-23 · **Practice:** lab `database`, the database experiment

## What

**PostgreSQL** is a program that keeps data in tables and answers questions about it. **SQL** is the language of these questions. In Kothok it holds everything that must not be lost: users, sources, chunks, facts, versions.

## Why

Files would work for one person. A database gives four promises that files do not give: many people at once, no half-finished changes, quick search, and rules that nobody can go around.

## Picture

```
 table "source"                               index on shop (like the index of a book)
 id │ shop │ title                            shop 7 ─► rows 12, 88, 301
 ───┼──────┼────────                          shop 8 ─► rows 5, 41
 12 │  7   │ Menu
 13 │  9   │ Prices      without index: read all 200,000 rows      7.4 ms
 88 │  7   │ Returns     with index:    jump to 100 rows           0.3 ms
```

## Level 1: zero

**1. Four sentences for almost everything.**

```sql
SELECT title, status FROM source WHERE shop = 7 ORDER BY created_at DESC LIMIT 20;
INSERT INTO source (shop, title) VALUES (7, 'Menu');
UPDATE source SET status = 'done' WHERE id = 12;
DELETE FROM source WHERE id = 12;
```

`UPDATE` or `DELETE` **without** `WHERE` changes every row. Write the `WHERE` first.

**2. Keys join tables.** Every row has a **primary key**: its name tag. A **foreign key** points to another table: `page.source_id` says which source a page belongs to. The database refuses a page for a source that does not exist.

**3. JOIN puts them side by side.**

```sql
SELECT s.title, count(p.id) AS pages
FROM source s LEFT JOIN page p ON p.source_id = s.id
WHERE s.shop = 7
GROUP BY s.id;
```

`JOIN` keeps only sources with pages. `LEFT JOIN` keeps every source, also one with 0 pages.

## Level 2: medium

**4. Transactions: all or nothing.** Publishing a version changes two rows: the old one becomes `retired`, the new one `live`. If the power goes off in between, the shop would have no agent. So both belong in one transaction:

```sql
BEGIN;
UPDATE agent_version SET status = 'retired' WHERE status = 'live';
UPDATE agent_version SET status = 'live' WHERE number = 4;
COMMIT;
```

**5. An index is a sorted helper list.** It makes reading quicker and writing a little slower, and it needs space. Make one for the columns in your `WHERE`, `JOIN` and `ORDER BY`.

The order of columns matters. Kothok has an index on `(workspace_id, status, created_at)`: like a phone book sorted by city, then family name, then first name. It helps for "city" and "city + family name". It does not help much if you only know the first name.

**6. `EXPLAIN ANALYZE` shows what really happens.**

```sql
EXPLAIN ANALYZE SELECT * FROM source WHERE shop = 7;
```

| You read | It means |
|---|---|
| `Seq Scan` | Reads the whole table. Fine for small tables |
| `Index Scan`, `Bitmap Heap Scan` | Uses an index |
| `rows=100` next to `actual rows=90000` | The planner guessed badly: run `ANALYZE` |

**7. The N+1 trap.** Get 100 sources, then ask for the pages of each one: 1 + 100 questions.

| Way | Time |
|---|---|
| 1 + 100 queries | 16.8 ms |
| One JOIN | 0.34 ms |

That is about 50 times slower, on the same machine. With a network between them it is much worse, because every question travels.

## Level 3: deep

**8. How many people read and write at once: MVCC.** PostgreSQL does not overwrite a row. It writes a **new version** of the row. Readers continue to see the old one until the change is committed. So readers do not wait for writers. Old versions are cleaned up later by `VACUUM`.

**9. Locks.** Two people change the **same** row: the second one waits. Two transactions that wait for each other are a **deadlock**; PostgreSQL stops one of them. Two rules help: keep transactions short, and change rows always in the same order. Never wait for an AI model inside a transaction.

**10. Rules inside the database.** `UNIQUE`, `NOT NULL`, `CHECK` and foreign keys are true even when the code has a bug. Kothok goes further: **Row-Level Security** adds "only this workspace" to every query ([lesson 13](../lessons/part-3-backend/13-tenant-isolation.md)).

**11. UUIDv7 as id.** Normal numbers (1, 2, 3) tell strangers how many customers you have. Random UUIDs are scattered all over the index. UUIDv7 begins with the time: nobody can guess it, and new rows sit together. See `uuid7()` in [db.py](../../kothok/backend/app/core/db.py).

**12. Extensions.** `pgvector` adds search by meaning, `pg_trgm` adds search by letters. So Kothok needs no second database ([guide 10](g10-embeddings-pgvector.md), [guide 11](g11-hybrid-search.md)).

**13. Changing tables safely.** Alembic keeps every change as a numbered file ([lesson 12](../lessons/part-3-backend/12-database-migrations.md)). On a big live table be careful: a normal `CREATE INDEX` stops all writing until it is finished. `CREATE INDEX CONCURRENTLY` does not.

## In Kothok

- Tables with their indexes: [sources/models.py](../../kothok/backend/app/modules/sources/models.py)
- The migrations: [alembic/versions](../../kothok/backend/alembic/versions)
- SQL written by hand where speed counts: [retrieval.sql](../../kothok/backend/app/modules/answer_engine/retrieval.sql)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g06 -->

## Practice: lab `database`

It uses SQLite, a small database that is part of Python.

- 🟢 `pages_per_source`: one LEFT JOIN · 🟡 `add_index`: the right columns in the right order · 🔴 `publish`: both or nothing

```bash
python3 practice/check.py database
```

Then run the real measurement on PostgreSQL. The commands are in `experiments/README.md`.

## Check yourself

<details><summary>Why not put an index on every column?</summary>

Every INSERT and UPDATE must also change every index, and each index needs memory. Make indexes for real questions.
</details>
<details><summary>Seq Scan on a table with 50 rows. A problem?</summary>

No. Reading 50 rows is quicker than looking into an index first. PostgreSQL knows that and chooses it by itself.
</details>

## Summary

Tables, keys and joins hold the data. Transactions make changes whole. Indexes make search quick. `EXPLAIN` tells the truth. The database is also the last guard of your rules.
