# Lesson 13: Tenant isolation with RLS

**Feature:** F0-5 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 6: PostgreSQL and SQL, zero to deep](../../guides/g06-postgresql.md)

## What

**Multi-tenant** means many businesses share one system. A **tenant** is one business, here a *workspace*. **RLS** (Row-Level Security) makes PostgreSQL itself hide other tenants' rows.

## Why

Hundreds of queries, three developers. One day somebody forgets `WHERE workspace_id = ...`. Without RLS, a bank sees a shop's data, and Kothok is finished. With RLS, that same bug returns **zero rows**.

## Picture

<!-- viz:13-rls -->

```
 Code: SELECT * FROM source          (the developer forgot the filter!)
             │
             ▼
 ┌── PostgreSQL, role "app" ────────────────────────┐
 │ policy: workspace_id = app.workspace_id           │
 │   red row    ✓ shown                              │
 │   blue row   ✗ does not exist for you             │
 │   nothing set?  ─► no rows at all                 │
 └───────────────────────────────────────────────────┘
```

## Step by step

**1. Turn it on, for everyone:**

```sql
ALTER TABLE source ENABLE ROW LEVEL SECURITY;
ALTER TABLE source FORCE ROW LEVEL SECURITY;   -- also for the table's owner
```

**2. The rule:**

```sql
CREATE POLICY own_source ON source
  USING      (workspace_id = NULLIF(current_setting('app.workspace_id', true), '')::uuid)
  WITH CHECK (workspace_id = NULLIF(current_setting('app.workspace_id', true), '')::uuid);
```

- `USING` decides which rows you can see.
- `WITH CHECK` decides which rows you can write. Without it, red could write a row *into* blue.
- `current_setting(..., true)` gives nothing if it is not set, and `NULLIF` turns empty text into NULL. `workspace_id = NULL` is never true, so: **no setting, no rows.** This is called *fail closed*.

**3. Say who you are, per transaction:**

```python
async with tenant_session(workspace_id) as session:   # set_config(..., true)
    rows = await session.execute(select(Source))
```

The `true` means "only in this transaction". Connections are reused by a **pool**. Without it, the next customer would get the last customer's workspace.

**4. Use a weak role.** The app logs in as `app`, which has `NOBYPASSRLS`. Admins skip RLS, so the app must never be admin.

## The chicken and egg problem

At login we do not know the workspace yet, so RLS hides everything. The solution is a **narrow door**: a `SECURITY DEFINER` function. It runs with more rights but answers only one small question, for example `resolve_widget(public_key)`. Such a function must fix its `search_path`, or an attacker could trick it into using a fake table.

## Defence in depth

Kothok filters in the code **and** in the database. In addition, CI has a test that tries to read another workspace, and every agent test suite has an isolation question ([lesson 30](../part-7-verification/30-test-callers.md)).

## In Kothok

[rls.py](../../../kothok/backend/app/core/rls.py) writes these statements for each new table · [db.py](../../../kothok/backend/app/core/db.py) has `tenant_session` · [test_rls_isolation.py](../../../kothok/backend/tests/test_rls_isolation.py) · [ADR-0007](../../../kothok/docs/03-decisions/adr/0007-tenant-isolation-rls.md)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-13 -->

## Practice

In mini-kothok, add a source in `red-shop` first. Then open the database as the **weak** role:

```bash
docker compose exec db psql "postgresql://app:app@127.0.0.1/mini"
```

- 🟢 Run `SELECT title FROM source;`. How many rows? Why?
- 🟡 Run these four lines:
  ```sql
  BEGIN;
  SELECT set_config('app.workspace_id', find_workspace('red-shop')::text, true);
  SELECT title FROM source;
  COMMIT;
  ```
  Then `SELECT title FROM source;` again. Why is it empty?
- 🔴 Set yourself to red, and try to write into blue: `INSERT INTO source (workspace_id, title, body) VALUES (find_workspace('blue-shop'), 'x', 'x');`. Read the error. Which half of the policy stopped you?

## Check yourself

<details><summary>Why not a separate database for each customer?</summary>

Strong isolation, but 500 customers means 500 databases to migrate and back up. It stays possible later for one big bank.
</details>

## Summary

RLS makes the database refuse other tenants' rows, even when our code has a bug. Set the workspace per transaction, use a weak role, and when nothing is set, show nothing.

**Go deeper, from zero:** [Guide 7: SQLAlchemy, asyncpg and Alembic](../../guides/g07-sqlalchemy.md)

---

← [12 Database and migrations](../part-3-backend/12-database-migrations.md) · [Syllabus](../../SYLLABUS.md) · [14 Sign-in, sessions, CSRF, roles](../part-3-backend/14-auth.md) →
