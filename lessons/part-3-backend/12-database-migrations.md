# Lesson 12: Database and migrations

**Feature:** F0-3 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 6: PostgreSQL and SQL, zero to deep](../../guides/g06-postgresql.md)

## What

A **database** keeps data in tables, with rules it enforces itself. A **migration** is a small numbered script that changes the tables.

## Why

Code changes with Git. The database also changes, but it holds real data, so you cannot just replace it. Migrations are "Git for tables".

## Picture: the main tables

<!-- viz:12 -->

```
 app_user ──< workspace_member >── workspace
                                      │ (every table below has workspace_id)
      ┌──────────────┬────────────────┼───────────────┬──────────────┐
   source         agent_version    vocabulary      test_run      conversation
      │                                               │              │
  source_page                                    test_result      message
      │                                                           handoff
  knowledge_chunk     extracted_fact
```

`──<` means "one has many".

## Step by step: words

| Word | Meaning | Example |
|---|---|---|
| Primary key | The unique id of a row | `id uuid` |
| Foreign key | This row belongs to that row | `chunk.source_id` |
| `ON DELETE CASCADE` | Delete the children too | Delete a source, its chunks go |
| Unique constraint | The database refuses doubles | One live version per workspace |
| Index | Like the index of a book | Find by `workspace_id` fast |
| Transaction | All or nothing | New version **and** its audit log |

**Transactions** matter most. If the computer stops after step 1 of 2, a transaction undoes step 1.

**Let the database guard the rules.** Two owners press "Publish" in the same second. Code that says "check, then write" can fail, because both check first. A *partial unique index* cannot:

```sql
CREATE UNIQUE INDEX uq_one_live ON agent_version (workspace_id) WHERE status = 'live';
```

## Why PostgreSQL for everything

It holds the rows, the vectors (`pgvector`) and the spelling search (`pg_trgm`). One database means one backup, one transaction and one isolation system. A separate vector database would need a second copy of all isolation rules ([ADR-0010](../../../kothok/docs/03-decisions/adr/0010-postgres-pgvector-trgm-exact-search.md)).

## Why UUIDv7 ids

- 1, 2, 3 tells everyone how many customers you have.
- A random UUID hides that, but new rows land everywhere in the index.
- **UUIDv7** begins with the time, so it hides the count and stays in order. See `uuid7()` in [db.py](../../../kothok/backend/app/core/db.py).

## Migrations in order

```
 0001 ─► 0002 users ─► 0002 source ─► 0003 workspace ─► 0003 source_page ─► 0004 chunk ─► 0005 agent ─► 0006 vocabulary
```

Two files are called 0002 because two people worked at the same time. The number is only a name. The real order is the `down_revision` line inside each file: "I come after this one". CI checks that there is **one** last step.

Kothok uses **Alembic** ([versions/](../../../kothok/backend/alembic/versions/0004_add_knowledge_chunk_table.py)). mini-kothok's [migrate.py](../../mini-kothok/migrate.py) is the same idea in 30 lines: run each new `.sql` file once, inside a transaction, and remember its name.

**Rule:** never edit a migration that others already ran. Add a new one.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-12 -->

## Practice

In mini-kothok:

- 🟢 `docker compose exec db psql -U admin mini`, then `\dt` and `\d chunk`. Find the foreign key. Leave with `\q`.
- 🟡 Add `migrations/0006_source_note.sql` with `ALTER TABLE source ADD COLUMN note text NOT NULL DEFAULT '';`. Run `docker compose up -d --build api`, then `docker compose logs migrate`. Run it again: why is nothing applied?
- 🔴 Put two statements in a new migration and make the second one wrong. Run it. Is the first one applied? Which line in `migrate.py` decides that?

Clean up: remove your files, then `docker compose down -v` and start again.

## Check yourself

<details><summary>Why did your column need a DEFAULT?</summary>

The table already has rows. `NOT NULL` without a default has no value for them, so PostgreSQL refuses.
</details>

## Summary

Tables have rules, and the database is the strongest place to keep them. Migrations change tables step by step, once each, in one line of order.

**Go deeper, from zero:** [Guide 6: PostgreSQL and SQL, zero to deep](../../guides/g06-postgresql.md) · [Guide 7: SQLAlchemy, asyncpg and Alembic](../../guides/g07-sqlalchemy.md)

---

← [11 The path of one request](../part-3-backend/11-request-path.md) · [Syllabus](../../SYLLABUS.md) · [13 Tenant isolation with RLS](../part-3-backend/13-tenant-isolation.md) →
