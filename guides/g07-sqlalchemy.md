# Guide 7: SQLAlchemy, asyncpg and Alembic

**For:** you read guide 6 · **Practice:** Kothok's `db.py`, mini-kothok

## What

Three tools stand between Python and PostgreSQL:

| Tool | Job |
|---|---|
| **asyncpg** | The driver: speaks PostgreSQL's language over the network |
| **SQLAlchemy** | The ORM: tables as Python classes, rows as objects |
| **Alembic** | Changes the tables, step by step, in the same order everywhere |

*ORM* means Object-Relational Mapper: it translates between objects and rows.

## Why

SQL as text inside Python has two dangers: typing mistakes that nobody sees, and **SQL injection**, where a visitor's text becomes part of the command. An ORM builds the SQL and keeps values separate.

## Picture

<!-- viz:g07-session -->

## Level 1: zero

**1. A table is a class.**

```python
class Source(TenantMixin, Base):
    __tablename__ = "source"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid7)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    url: Mapped[str | None] = mapped_column(String(2000), nullable=True)
```

`TenantMixin` brings `workspace_id`, `created_at` and `updated_at`, so no table can forget them.

**2. A question is built from pieces.**

```python
stmt = select(Source).order_by(Source.created_at.desc())
if status is not None:
    stmt = stmt.where(Source.status == status)
rows = (await session.execute(stmt)).scalars().all()
```

Nothing is asked until `execute`. The value of `status` travels **separately** from the SQL, so it can never become a command.

## Level 2: medium

**3. The session is a shopping basket.**

| Step | What happens |
|---|---|
| `session.add(row)` | Put it into the basket. No SQL yet |
| `await session.flush()` | Send the SQL. Others cannot see it yet |
| `commit` | Now it is real for everybody |
| `rollback` | Empty the basket, as if nothing happened |

In Kothok nobody writes `commit`. `session.begin()` inside `tenant_session` commits at the end of the block, and rolls back when an error comes.

**4. The pool lends connections.** Opening a connection is slow. So SQLAlchemy keeps some open: 5 always, and 10 more when needed. That is where the number **15** in [deep dive 2](../deep-dives/d2-many-people-at-once.md) comes from. The 16th request waits. `pool_pre_ping=True` asks "are you alive?" first: one small trip more, and no broken connection after a restart.

**5. N+1 hides inside an ORM.** `source.pages` looks like a normal field. But it can start a new query for every source. With async SQLAlchemy this even raises an error (`MissingGreenlet`), because a hidden wait is not allowed. Say it openly:

```python
select(Source).options(selectinload(Source.pages))   # two queries, not 101
```

**6. `expire_on_commit=False`.** Normally objects become "old" after a commit, and the next look at a field asks the database again. In async code this would be a hidden query. So Kothok switches it off.

## Level 3: deep

**7. Session per request, engine per program.** The engine with its pool is made once. A session is made for each piece of work and is never shared between two tasks running at the same time. Two parallel searches need two sessions.

**8. `set_config` and pooled connections.** `tenant_session` tells PostgreSQL the workspace with `set_config('app.workspace_id', ..., true)`. The last word, `true`, means: only for this transaction. The connection goes back to the pool afterwards. Without `true`, the next request could get a connection that still carries **another shop's** id. One small word protects all tenants.

**9. ORM or raw SQL?** Kothok uses both ([ADR-0009](../../kothok/docs/03-decisions/adr/0009-fastapi-sqlalchemy-raw-sql-hot-path.md)).

| Use | For | Why |
|---|---|---|
| ORM | normal create, read, change, delete | short and safe |
| SQL by hand, with `:parameters` | hybrid search | window functions and exact control of the plan |

**10. Alembic compares, you decide.** `alembic revision --autogenerate` compares classes and tables, and writes a file. Always read it: it sees a renamed column as "delete one, add one", and the data would be gone.

**11. Expand, then contract.** During a deployment old and new code run at the same time for a moment. So rename a column in steps:

```
 1 add the new column ─► 2 code writes both ─► 3 copy old rows ─► 4 code reads the new one ─► 5 drop the old one
```

**12. An engine per event loop.** An async engine belongs to the loop in which it was used first. That is why Kothok's tests call `dispose()` and `cache_clear()` after each test ([conftest.py](../../kothok/backend/tests/conftest.py)).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g07 -->

## Practice

- 🟢 Read [db.py](../../kothok/backend/app/core/db.py) from top to bottom. Find the engine, the session factory, and the word `true`.
- 🟡 In `list_sources` in [service.py](../../kothok/backend/app/modules/sources/service.py), count the trips to the database: ping, begin, set_config, select, commit. Which ones could be saved, and what would you lose?
- 🔴 Add a column `note` to `source` in mini-kothok with a new file in `mini-kothok/migrations`. Then write how you would remove it again without breaking running code.

## Check yourself

<details><summary>flush or commit: when can another user see the row?</summary>

Only after commit. Flush sends the SQL, but it stays inside your transaction.
</details>
<details><summary>Why does text("... WHERE title = :t") stop SQL injection, but an f-string does not?</summary>

With `:t` the value travels separately and is never read as SQL. An f-string mixes the visitor's text into the command.
</details>

## Summary

Classes for tables, a session for each piece of work, one pool for the program. Say openly what you load. Keep the workspace inside the transaction. Read every migration before you run it.
