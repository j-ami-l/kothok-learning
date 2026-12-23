# পাঠ 13: RLS দিয়ে দোকান আলাদা রাখা

**ফিচার:** F0-5 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 6: PostgreSQL আর SQL, শূন্য থেকে গভীর](../../guides/g06-postgresql.md)

## কী

**Multi-tenant** মানে অনেক ব্যবসা একই সিস্টেম ভাগ করে। **Tenant** হলো একটা ব্যবসা, এখানে একটা *workspace*। **RLS** (Row-Level Security) দিয়ে PostgreSQL নিজেই অন্য tenant-এর সারি লুকিয়ে রাখে।

## কেন

শত শত query, তিনজন developer। একদিন কেউ `WHERE workspace_id = ...` লিখতে ভুলবেই। RLS না থাকলে ব্যাংক দেখবে দোকানের তথ্য, আর Kothok শেষ। RLS থাকলে ওই একই bug ফেরত দেয় **শূন্যটা সারি**।

## ছবি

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

## ধাপে ধাপে

**1. চালু করুন, সবার জন্য:**

```sql
ALTER TABLE source ENABLE ROW LEVEL SECURITY;
ALTER TABLE source FORCE ROW LEVEL SECURITY;   -- also for the table's owner
```

**2. নিয়মটা:**

```sql
CREATE POLICY own_source ON source
  USING      (workspace_id = NULLIF(current_setting('app.workspace_id', true), '')::uuid)
  WITH CHECK (workspace_id = NULLIF(current_setting('app.workspace_id', true), '')::uuid);
```

- `USING` ঠিক করে কোন সারি দেখতে পাবেন।
- `WITH CHECK` ঠিক করে কোন সারি লিখতে পারবেন। এটা না থাকলে red *blue-র ভেতরে* সারি লিখে দিতে পারত।
- `current_setting(..., true)` সেট করা না থাকলে কিছুই দেয় না, আর `NULLIF` খালি লেখাকে NULL বানায়। `workspace_id = NULL` কখনো সত্যি হয় না, তাই: **setting নেই, সারিও নেই।** একে বলে *fail closed*, মানে সন্দেহ হলে বন্ধ।

**3. প্রতিটা transaction-এ বলুন আপনি কে:**

```python
async with tenant_session(workspace_id) as session:   # set_config(..., true)
    rows = await session.execute(select(Source))
```

এই `true` মানে "শুধু এই transaction-এ"। Connection-গুলো একটা **pool** থেকে বারবার ব্যবহার হয়। এটা না থাকলে পরের কাস্টমার আগের কাস্টমারের workspace পেয়ে যেত।

**4. দুর্বল role ব্যবহার করুন।** App লগইন করে `app` নামে, যার আছে `NOBYPASSRLS`। Admin RLS এড়িয়ে যায়, তাই app কখনো admin হবে না।

## ডিম আগে না মুরগি আগে

লগইনের সময় আমরা workspace-টা এখনও জানি না, তাই RLS সব লুকিয়ে রাখে। সমাধান একটা **সরু দরজা**: একটা `SECURITY DEFINER` function। এটা বেশি ক্ষমতা নিয়ে চলে, কিন্তু শুধু একটা ছোট প্রশ্নের উত্তর দেয়, যেমন `resolve_widget(public_key)`। এমন function-কে নিজের `search_path` বেঁধে দিতে হয়, নইলে আক্রমণকারী তাকে নকল টেবিল ধরিয়ে দিতে পারে।

## একের পর এক দেয়াল

Kothok কোডে ছাঁকে **আর** database-এও ছাঁকে। তার ওপর CI-তে একটা test অন্য workspace পড়ার চেষ্টা করে, আর প্রতিটা agent-এর পরীক্ষায় আলাদা রাখার একটা প্রশ্ন থাকে ([পাঠ 30](../part-7-verification/30-test-callers.md))।

## Kothok-এ কোথায়

[rls.py](../../../../kothok/backend/app/core/rls.py) প্রতিটা নতুন টেবিলের জন্য এই statement লেখে · [db.py](../../../../kothok/backend/app/core/db.py)-তে আছে `tenant_session` · [test_rls_isolation.py](../../../../kothok/backend/tests/test_rls_isolation.py) · [ADR-0007](../../../../kothok/docs/03-decisions/adr/0007-tenant-isolation-rls.md)

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-13 -->

## অনুশীলন

mini-kothok-এ আগে `red-shop`-এ একটা source যোগ করুন। তারপর **দুর্বল** role দিয়ে database খুলুন:

```bash
docker compose exec db psql "postgresql://app:app@127.0.0.1/mini"
```

- 🟢 `SELECT title FROM source;` চালান। কয়টা সারি? কেন?
- 🟡 এই চারটা লাইন চালান:
  ```sql
  BEGIN;
  SELECT set_config('app.workspace_id', find_workspace('red-shop')::text, true);
  SELECT title FROM source;
  COMMIT;
  ```
  তারপর আবার `SELECT title FROM source;`। এবার খালি কেন?
- 🔴 নিজেকে red বানান, আর blue-তে লেখার চেষ্টা করুন: `INSERT INTO source (workspace_id, title, body) VALUES (find_workspace('blue-shop'), 'x', 'x');`। Error-টা পড়ুন। Policy-র কোন অর্ধেক আপনাকে থামাল?

## নিজেকে যাচাই করুন

<details><summary>প্রতিটা কাস্টমারের জন্য আলাদা database নয় কেন?</summary>

আলাদা রাখাটা খুব শক্ত হতো, কিন্তু 500 কাস্টমার মানে 500টা database-এর migration আর backup। পরে কোনো একটা বড় ব্যাংকের জন্য এটা করা সম্ভব।
</details>

## সারাংশ

আমাদের কোডে bug থাকলেও RLS-এর কারণে database অন্য tenant-এর সারি দেয় না। প্রতি transaction-এ workspace সেট করুন, দুর্বল role ব্যবহার করুন, আর কিছু সেট না থাকলে কিছুই দেখাবেন না।

**শূন্য থেকে গভীরে:** [গাইড 7: SQLAlchemy, asyncpg আর Alembic](../../guides/g07-sqlalchemy.md)
