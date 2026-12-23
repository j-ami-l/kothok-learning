# গাইড 6: PostgreSQL আর SQL, শূন্য থেকে গভীর

**কার জন্য:** একদম নতুনদের, SQL জানা লাগে না · **ধরন:** এই ল্যাপটপে মাপা, 2026-12-23 · **অনুশীলন:** lab `database`, database-এর experiment

## কী

**PostgreSQL** একটা প্রোগ্রাম, যা টেবিলে তথ্য রাখে আর সে সম্পর্কে প্রশ্নের উত্তর দেয়। **SQL** সেই প্রশ্নের ভাষা। যা হারানো চলবে না, Kothok-এ তার সব এখানে: user, source, chunk, fact, version।

## কেন

একজনের জন্য ফাইলই যথেষ্ট হতো। Database চারটা কথা দেয়, যা ফাইল দেয় না: একসাথে অনেক মানুষ, আধা বদল নেই, দ্রুত খোঁজা, আর এমন নিয়ম যা কেউ এড়াতে পারে না।

## ছবি

```
 table "source"                               index on shop (like the index of a book)
 id │ shop │ title                            shop 7 ─► rows 12, 88, 301
 ───┼──────┼────────                          shop 8 ─► rows 5, 41
 12 │  7   │ Menu
 13 │  9   │ Prices      without index: read all 200,000 rows      7.4 ms
 88 │  7   │ Returns     with index:    jump to 100 rows           0.3 ms
```

## ধাপ 1: শূন্য

**1. প্রায় সব কিছুর জন্য চারটা বাক্য।**

```sql
SELECT title, status FROM source WHERE shop = 7 ORDER BY created_at DESC LIMIT 20;
INSERT INTO source (shop, title) VALUES (7, 'Menu');
UPDATE source SET status = 'done' WHERE id = 12;
DELETE FROM source WHERE id = 12;
```

`WHERE` **ছাড়া** `UPDATE` বা `DELETE` প্রতিটা সারি বদলে দেয়। আগে `WHERE` লিখুন।

**2. Key টেবিল জোড়া দেয়।** প্রতিটা সারির একটা **primary key** থাকে: তার নামের ব্যাজ। **Foreign key** অন্য টেবিলের দিকে দেখায়: `page.source_id` বলে পাতাটা কোন source-এর। যে source নেই তার পাতা database মানা করে।

**3. JOIN দুটোকে পাশাপাশি রাখে।**

```sql
SELECT s.title, count(p.id) AS pages
FROM source s LEFT JOIN page p ON p.source_id = s.id
WHERE s.shop = 7
GROUP BY s.id;
```

`JOIN` রাখে শুধু পাতা আছে এমন source। `LEFT JOIN` রাখে সব source, 0 পাতার গুলোও।

## ধাপ 2: মাঝারি

**4. Transaction: হয় সব, নয় কিছুই না।** একটা version publish করলে দুটো সারি বদলায়: পুরোনোটা হয় `retired`, নতুনটা `live`। মাঝখানে বিদ্যুৎ গেলে দোকানের কোনো agent থাকত না। তাই দুটোই এক transaction-এ:

```sql
BEGIN;
UPDATE agent_version SET status = 'retired' WHERE status = 'live';
UPDATE agent_version SET status = 'live' WHERE number = 4;
COMMIT;
```

**5. Index হলো সাজানো একটা সহায়ক তালিকা।** পড়া দ্রুত হয়, লেখা একটু ধীর হয়, আর জায়গা লাগে। যে কলাম আপনার `WHERE`, `JOIN` আর `ORDER BY`-এ থাকে, তার জন্য বানান।

কলামের ক্রম গুরুত্বপূর্ণ। Kothok-এ `(workspace_id, status, created_at)`-এর ওপর একটা index আছে: যেন ফোনবুক, আগে শহর, তারপর বংশের নাম, তারপর নিজের নাম ধরে সাজানো। "শহর" আর "শহর + বংশের নাম" দিয়ে খোঁজা সহজ। শুধু নিজের নাম জানলে তেমন লাভ নেই।

**6. `EXPLAIN ANALYZE` দেখায় সত্যি কী ঘটে।**

```sql
EXPLAIN ANALYZE SELECT * FROM source WHERE shop = 7;
```

| আপনি পড়েন | এর মানে |
|---|---|
| `Seq Scan` | পুরো টেবিল পড়ে। ছোট টেবিলে ঠিক আছে |
| `Index Scan`, `Bitmap Heap Scan` | Index ব্যবহার করে |
| `actual rows=90000`-এর পাশে `rows=100` | Planner ভুল আন্দাজ করেছে: `ANALYZE` চালান |

**7. N+1-এর ফাঁদ।** 100টা source আনুন, তারপর প্রতিটার পাতা চান: 1 + 100টা প্রশ্ন।

| উপায় | সময় |
|---|---|
| 1 + 100টা query | 16.8 ms |
| একটা JOIN | 0.34 ms |

একই কম্পিউটারে প্রায় 50 গুণ ধীর। মাঝে network থাকলে আরও খারাপ, কারণ প্রতিটা প্রশ্নকে যেতে হয়।

## ধাপ 3: গভীর

**8. একসাথে অনেকে পড়ে আর লেখে কীভাবে: MVCC।** PostgreSQL সারির ওপর লেখে না। সারির **নতুন একটা version** লেখে। বদল commit হওয়া পর্যন্ত পাঠকরা পুরোনোটাই দেখে। তাই পাঠককে লেখকের জন্য অপেক্ষা করতে হয় না। পুরোনো version পরে `VACUUM` পরিষ্কার করে।

**9. Lock.** দুজন **একই** সারি বদলালে দ্বিতীয়জন অপেক্ষা করে। দুটো transaction একে অন্যের অপেক্ষায় থাকলে সেটা **deadlock**; PostgreSQL একটাকে থামায়। দুটো নিয়ম কাজে দেয়: transaction ছোট রাখুন, আর সারি সবসময় একই ক্রমে বদলান। Transaction-এর ভেতরে কখনো AI মডেলের অপেক্ষা নয়।

**10. Database-এর ভেতরের নিয়ম।** কোডে bug থাকলেও `UNIQUE`, `NOT NULL`, `CHECK` আর foreign key সত্যি থাকে। Kothok আরও এগোয়: **Row-Level Security** প্রতিটা query-তে "শুধু এই workspace" যোগ করে ([পাঠ 13](../lessons/part-3-backend/13-tenant-isolation.md))।

**11. Id হিসেবে UUIDv7।** সাধারণ সংখ্যা (1, 2, 3) অচেনা লোককে বলে দেয় আপনার কত কাস্টমার। এলোমেলো UUID index জুড়ে ছড়িয়ে থাকে। UUIDv7 শুরু হয় সময় দিয়ে: কেউ আন্দাজ করতে পারে না, আর নতুন সারি কাছাকাছি থাকে। দেখুন [db.py](../../../kothok/backend/app/core/db.py)-তে `uuid7()`।

**12. Extension.** `pgvector` মানে ধরে খোঁজা আনে, `pg_trgm` অক্ষর ধরে খোঁজা। তাই Kothok-এর দ্বিতীয় database লাগে না ([গাইড 10](g10-embeddings-pgvector.md), [গাইড 11](g11-hybrid-search.md))।

**13. নিরাপদে টেবিল বদলানো।** Alembic প্রতিটা বদল নম্বর দেওয়া ফাইলে রাখে ([পাঠ 12](../lessons/part-3-backend/12-database-migrations.md))। চালু বড় টেবিলে সাবধান: সাধারণ `CREATE INDEX` শেষ না হওয়া পর্যন্ত সব লেখা থামায়। `CREATE INDEX CONCURRENTLY` থামায় না।

## Kothok-এ কোথায়

- টেবিল আর তাদের index: [sources/models.py](../../../kothok/backend/app/modules/sources/models.py)
- Migration-গুলো: [alembic/versions](../../../kothok/backend/alembic/versions)
- গতি যেখানে জরুরি, সেখানে হাতে লেখা SQL: [retrieval.sql](../../../kothok/backend/app/modules/answer_engine/retrieval.sql)

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g06 -->

## অনুশীলন: lab `database`

এতে SQLite ব্যবহার হয়, Python-এর সাথেই থাকা ছোট একটা database।

- 🟢 `pages_per_source`: একটা LEFT JOIN · 🟡 `add_index`: ঠিক কলাম, ঠিক ক্রমে · 🔴 `publish`: দুটোই বা কিছুই না

```bash
python3 practice/check.py database
```

তারপর PostgreSQL-এ আসল মাপটা চালান। কমান্ডগুলো `experiments/README.md`-তে।

## নিজেকে যাচাই করুন

<details><summary>প্রতিটা কলামে index দিই না কেন?</summary>

প্রতিটা INSERT আর UPDATE-এ সব index-ও বদলাতে হয়, আর প্রতিটা index memory নেয়। আসল প্রশ্নের জন্য index বানান।
</details>
<details><summary>50 সারির টেবিলে Seq Scan। সমস্যা?</summary>

না। আগে index দেখার চেয়ে 50 সারি পড়া দ্রুত। PostgreSQL সেটা জানে, নিজেই বেছে নেয়।
</details>

## সারাংশ

টেবিল, key আর join তথ্য রাখে। Transaction বদলকে গোটা রাখে। Index খোঁজা দ্রুত করে। `EXPLAIN` সত্যি বলে। আর database আপনার নিয়মের শেষ পাহারাদার।
