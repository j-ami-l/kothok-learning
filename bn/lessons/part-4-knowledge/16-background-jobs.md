# পাঠ 16: Background job

**ফিচার:** F2-3 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 8: Redis আর arq, শূন্য থেকে গভীর](../../guides/g08-redis-arq.md)

## কী

**Background job** হলো এমন কাজ, যা পরে অন্য একটা প্রোগ্রাম করে। সেই প্রোগ্রাম হলো **worker**।

## কেন

PDF পড়তে এক মিনিট লাগতে পারে। ব্রাউজারের request-এর আধা সেকেন্ডের কম লাগা উচিত। তাই API সাথে সাথে বলে "পেয়েছি", আর ধীর অংশটা করে worker।

## ছবি

<!-- viz:16 -->

```
 Browser        API                 Redis queue          Worker
   │─ upload ──►│                       │                  │
   │            │─ row: pending         │                  │
   │            │─ enqueue job ────────►│                  │
   │◄─ 201 ─────│                       │── take job ─────►│ row: processing
   │                                                       │ parse, chunk, save
   │─ "how is it?" every 3 s ─► API ─► row                 │ row: done / failed
```

## ধাপে ধাপে: ভালো job-এর নিয়ম

**1. Job নিয়ে যায় id, তথ্য নয়।** `ingest_source(workspace_id, source_id)`। Worker টাটকা তথ্য পড়ে, আর নিজের `tenant_session` খোলে।

**2. Idempotent।** *দুবার চালালেও ফল একবারের মতোই।* এটা জরুরি, কারণ worker কাজ শেষ করে "শেষ" বলার আগেই থেমে যেতে পারে, তখন queue job-টা আবার দেয়।

```
 Bad:   INSERT chunks                     twice ─► double chunks
 Good:  DELETE old, then INSERT, in one transaction   twice ─► same chunks
```

**3. দুই ধরনের ব্যর্থতা।**

| ব্যর্থতা | আবার চেষ্টা? |
|---|---|
| Storage সাড়া দেয়নি | হ্যাঁ: 2 s অপেক্ষা, তারপর 4 s, তারপর 8 s |
| PDF-টা নষ্ট | না, এটা সবসময় নষ্টই থাকবে। User-কে কারণ বলুন |

প্রতিবার বেশি অপেক্ষা করাকে বলে **backoff**। এতে অসুস্থ service সেরে ওঠার সময় পায়।

**4. সবসময় একটা শেষে পৌঁছান।** `done` বা `failed`, সাথে মানুষ পড়তে পারে এমন কারণ। কখনো চিরকাল `processing` নয়।

**5. CPU-র কাজ thread-এ।** `asyncio.to_thread(parse, data)` worker-এর event loop-কে সচল রাখে ([পাঠ 10](../part-3-backend/10-async.md))।

**6. মানুষের যাচাই করা কাজ নষ্ট করবেন না।** কেউ chunk অনুমোদন দিয়ে ফেললে job চুপচাপ সেগুলো পাল্টাবে না।

## arq কেন?

এটা ছোট, async Python-এর জন্য বানানো, আর আমাদের আগে থেকে থাকা Redis-ই ব্যবহার করে। Celery বড়, আর sync যুগে জন্ম। যে ঝুঁকিটা মেনে নিয়েছি: arq এখন শুধু রক্ষণাবেক্ষণে আছে, তাই job-গুলো সাধারণ function থাকে, যাতে সহজে সরানো যায় ([ADR-0014](../../../../kothok/docs/03-decisions/adr/0014-arq-background-jobs.md))।

সম্পূর্ণ প্রোডাক্টে আলাদা queue আছে: `ingest`, `extract`, `embed`, `tests`, `grade`। তাই বড় একটা test চললেও ছোট একটা upload আটকায় না।

## Kothok-এ কোথায়

[jobs.py](../../../../kothok/backend/app/modules/sources/jobs.py) · [worker.py](../../../../kothok/backend/app/worker.py) · [queue.py](../../../../kothok/backend/app/core/queue.py)

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-16 -->

## অনুশীলন: lab `jobs` আর mini ধাপ 3

- 🟢 `wait_seconds` · 🟡 `save_chunks` · 🔴 `run_job`

```bash
python3 practice/check.py jobs
```

তারপর mini-kothok-এ চোখের সামনে একটা job দেখুন। এক terminal-এ চালান `docker compose logs -f worker`, আর ব্রাউজারে একটা source যোগ করুন।

🔴 [app/worker.py](../../../mini-kothok/app/worker.py) পড়ুন। কোন লাইনটা একে idempotent করে খুঁজুন। সেটা সরান, একটা source যোগ করুন, আর একই job দ্বিতীয়বার চালান। `chunk` টেবিলে কী দেখছেন?

## নিজেকে যাচাই করুন

<details><summary>Job queue-তে দেওয়ার আগেই "pending" status জমা করি কেন?</summary>

Worker আপনার ধারণার চেয়ে দ্রুত হতে পারে। সারিটা তখনও না থাকলে job কিছুই খুঁজে পায় না।
</details>

## সারাংশ

ধীর কাজ queue দিয়ে worker-এর কাছে যায়। ভালো job শুধু id নেয়, নিরাপদে দুবার চলতে পারে, যা সারতে পারে শুধু সেটাই আবার চেষ্টা করে, আর সবসময় পরিষ্কার একটা status দিয়ে শেষ হয়।

**শূন্য থেকে গভীরে:** [গাইড 8: Redis আর arq, শূন্য থেকে গভীর](../../guides/g08-redis-arq.md)
