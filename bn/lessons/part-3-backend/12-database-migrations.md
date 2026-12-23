# পাঠ 12: Database আর migration

**ফিচার:** F0-3 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 6: PostgreSQL আর SQL, শূন্য থেকে গভীর](../../guides/g06-postgresql.md)

## কী

**Database** টেবিলে তথ্য রাখে, আর নিজের নিয়ম নিজেই মানায়। **Migration** হলো নম্বর দেওয়া ছোট একটা script, যেটা টেবিল বদলায়।

## কেন

কোড বদলায় Git দিয়ে। Database-ও বদলায়, কিন্তু তাতে আসল তথ্য আছে, তাই পুরোটা পাল্টে দেওয়া যায় না। Migration হলো "টেবিলের জন্য Git"।

## ছবি: প্রধান টেবিলগুলো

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

`──<` মানে "একটার অনেকগুলো আছে"।

## ধাপে ধাপে: শব্দগুলো

| শব্দ | মানে | উদাহরণ |
|---|---|---|
| Primary key | একটা সারির একমাত্র id | `id uuid` |
| Foreign key | এই সারি ওই সারির অধীনে | `chunk.source_id` |
| `ON DELETE CASCADE` | সন্তানগুলোও মুছে দাও | Source মুছলে তার chunk-ও যায় |
| Unique constraint | Database একই জিনিস দুবার নেয় না | প্রতি workspace-এ একটাই live version |
| Index | বইয়ের শেষের সূচির মতো | `workspace_id` দিয়ে দ্রুত খোঁজা |
| Transaction | হয় সব, নয় কিছুই না | নতুন version **আর** তার audit log |

সবচেয়ে জরুরি হলো **transaction**। দুই ধাপের প্রথমটার পর কম্পিউটার বন্ধ হয়ে গেলে transaction প্রথম ধাপটা ফিরিয়ে নেয়।

**নিয়ম পাহারা দিক database।** দুজন মালিক একই সেকেন্ডে "Publish" চাপল। "আগে দেখো, পরে লেখো" ধরনের কোড ভুল করতে পারে, কারণ দুজনেই আগে দেখে ফেলে। কিন্তু একটা *partial unique index* ভুল করে না:

```sql
CREATE UNIQUE INDEX uq_one_live ON agent_version (workspace_id) WHERE status = 'live';
```

## সব কিছুর জন্য PostgreSQL কেন

এটা সারি রাখে, vector রাখে (`pgvector`), আর বানান ধরে খোঁজে (`pg_trgm`)। এক database মানে এক backup, এক transaction, আলাদা রাখার এক ব্যবস্থা। আলাদা vector database নিলে আলাদা রাখার সব নিয়ম দ্বিতীয়বার লিখতে হতো ([ADR-0010](../../../../kothok/docs/03-decisions/adr/0010-postgres-pgvector-trgm-exact-search.md))।

## UUIDv7 id কেন

- 1, 2, 3 দেখলে সবাই জেনে যায় আপনার কতজন কাস্টমার।
- এলোমেলো UUID সেটা লুকায়, কিন্তু নতুন সারি index-এর যেখানে সেখানে গিয়ে পড়ে।
- **UUIDv7** শুরু হয় সময় দিয়ে, তাই সংখ্যাও লুকায়, ক্রমও থাকে। দেখুন [db.py](../../../../kothok/backend/app/core/db.py)-তে `uuid7()`।

## Migration-এর ক্রম

```
 0001 ─► 0002 users ─► 0002 source ─► 0003 workspace ─► 0003 source_page ─► 0004 chunk ─► 0005 agent ─► 0006 vocabulary
```

দুটো ফাইলের নামই 0002, কারণ দুজন একই সময়ে কাজ করছিল। নম্বরটা শুধু নাম। আসল ক্রম হলো প্রতিটা ফাইলের ভেতরের `down_revision` লাইন: "আমি এর পরে আসি"। CI দেখে শেষ ধাপ যেন **একটাই** হয়।

Kothok ব্যবহার করে **Alembic** ([versions/](../../../../kothok/backend/alembic/versions/0004_add_knowledge_chunk_table.py))। mini-kothok-এর [migrate.py](../../../mini-kothok/migrate.py) একই ভাবনা, মাত্র 30 লাইনে: প্রতিটা নতুন `.sql` ফাইল একবার চালাও, একটা transaction-এর ভেতরে, আর তার নাম মনে রাখো।

**নিয়ম:** যে migration অন্যরা চালিয়ে ফেলেছে, সেটা কখনো বদলাবেন না। নতুন একটা যোগ করুন।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-12 -->

## অনুশীলন

mini-kothok-এ:

- 🟢 `docker compose exec db psql -U admin mini`, তারপর `\dt` আর `\d chunk`। Foreign key খুঁজুন। বের হতে `\q`।
- 🟡 `migrations/0006_source_note.sql` যোগ করুন, ভেতরে `ALTER TABLE source ADD COLUMN note text NOT NULL DEFAULT '';`। চালান `docker compose up -d --build api`, তারপর `docker compose logs migrate`। আবার চালান: এবার কিছুই যোগ হলো না কেন?
- 🔴 নতুন migration-এ দুটো statement দিন, দ্বিতীয়টা ভুল। চালান। প্রথমটা কি কাজ করেছে? `migrate.py`-র কোন লাইন সেটা ঠিক করে?

পরিষ্কার করুন: নিজের ফাইলগুলো মুছুন, তারপর `docker compose down -v` দিয়ে আবার শুরু।

## নিজেকে যাচাই করুন

<details><summary>আপনার column-এর DEFAULT লাগল কেন?</summary>

টেবিলে আগে থেকেই সারি আছে। Default ছাড়া `NOT NULL` হলে সেগুলোর জন্য কোনো মান থাকে না, তাই PostgreSQL রাজি হয় না।
</details>

## সারাংশ

টেবিলের নিয়ম থাকে, আর সেগুলো রাখার সবচেয়ে শক্ত জায়গা database। Migration টেবিল বদলায় ধাপে ধাপে, প্রতিটা একবার, এক সারিতে।

**শূন্য থেকে গভীরে:** [গাইড 6: PostgreSQL আর SQL, শূন্য থেকে গভীর](../../guides/g06-postgresql.md) · [গাইড 7: SQLAlchemy, asyncpg আর Alembic](../../guides/g07-sqlalchemy.md)
