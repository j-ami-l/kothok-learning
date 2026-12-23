# গাইড 8: Redis আর arq, শূন্য থেকে গভীর

**কার জন্য:** একদম নতুনদের · **ধরন:** এই ল্যাপটপে মাপা, 2026-12-23 · **অনুশীলন:** lab `cache` আর `jobs`, mini-kothok

## কী

**Redis** একটা প্রোগ্রাম, যা ছোট তথ্য memory-তে রাখে। খুব দ্রুত আর খুব সরল: একটা নাম, একটা মান। **arq** একটা Python library, যা পেছনের কাজের জন্য Redis-কে **job-এর তালিকা** হিসেবে ব্যবহার করে।

## কেন

PostgreSQL হলো নিরাপদ আর্কাইভ। Redis হলো টেবিলের ওপরের নোটপ্যাড। কিছু জিনিস দ্রুত লাগে আর হারালেও চলে: জমানো একটা উত্তর, একটা গণনা, একটা চিরকুট "ফাইল 7 পড়ো"।

## ছবি

<!-- viz:g08-job -->

## ধাপ 1: শূন্য

**1. চালিয়ে দেখুন।** Database-এর experiment চালু করুন (`experiments/README.md`), তারপর:

```bash
docker exec -it lab-redis redis-cli
```

```
SET greeting "hello"        OK
GET greeting                "hello"
SET code 1234 EX 10         gone after 10 seconds
INCR visits                 1, 2, 3 ...
```

**2. Kothok এটা কী কাজে লাগায়।**

| ব্যবহার | Redis-এর টুল | Redis হারিয়ে ফেললে |
|---|---|---|
| Job-এর সারি | sorted set | Source `pending` থেকে যায়: user আবার চেষ্টা করতে পারে |
| উত্তরের cache | শেষ সময় সহ লেখা | উত্তর আবার হিসাব করি |
| Rate limit | শেষ সময় সহ গণনা | কেউ কয়েকবার বেশি জিজ্ঞেস করতে পারে |

জরুরি সবকিছু PostgreSQL-এ। **নিয়ম: হারালে যদি কষ্ট হয়, সেটা শুধু Redis-এ থাকবে না।**

## ধাপ 2: মাঝারি

**3. প্রতিটা মানের একটা শেষ লাগে।** `EX 3600` হলো *TTL*, time to live। এটা না থাকলে memory ভরে যায়। তখন Redis-কে কিছু ফেলে দিতে হয় (`maxmemory-policy`), বা নতুন কিছু মানা করতে হয়।

**4. ভালো key।** `kothok:ans:{workspace}:{release}:{hash}`: প্রজেক্ট, উদ্দেশ্য, tenant, version, প্রশ্ন। Key-তে workspace থাকায় এক দোকান অন্য দোকানের উত্তর দেখে না। Release থাকায় পুরোনো উত্তর নিজে থেকেই অকেজো হয় ([পাঠ 28](../lessons/part-6-latency/28-cache-facts-rerank.md))।

**5. কাজের চেয়ে যাত্রার দাম বেশি।**

| উপায় | 100টা উত্তরের সময় |
|---|---|
| একটা GET | 0.06 ms |
| 100টা GET, একটার পর একটা | 5.9 ms |
| এক যাত্রায় 100টা GET (*pipeline*) | 0.6 ms |

Database-এর N+1-এর মতো একই নিয়ম: **যাত্রা গুনুন**।

**6. তিন ভাগে arq।**

```python
await pool.enqueue_job("ingest_file_job", workspace_id, source_id, _queue_name="ingest")   # the API

async def ingest_file_job(ctx, workspace_id, source_id): ...                               # the work

class IngestWorkerSettings:                                                                # the worker
    functions = [ingest_file_job, chunk_source_job]
    queue_name = "ingest"
    max_tries = 3
```

Redis দিয়ে যায় শুধু function-এর **নাম** আর ছোট মান। ফাইল কখনো পাঠাবেন না, শুধু তার id।

## ধাপ 3: গভীর

**7. "অন্তত একবার", কখনো "ঠিক একবার" নয়।** কাজ শেষ করে "হয়ে গেছে" বলার আগেই worker মরে যেতে পারে। তখন job আবার চলে। তাই job হতে হবে **idempotent**: দুবার চললেও ফল একবারের মতোই। Kothok এক transaction-এ source-এর সব পাতা বদলে দেয়। দ্বিতীয়বার যোগ করে না ([পাঠ 16](../lessons/part-4-knowledge/16-background-jobs.md))।

**8. আবার চেষ্টা, তবে সাথে সাথে নয়।** `raise Retry(defer=2**job_try)` অপেক্ষা করে 2, তারপর 4 সেকেন্ড। ওপাশ সামলে ওঠার সময় পায়। নষ্ট PDF কখনো ভালো হবে না, তাই Kothok সেটা আবার চেষ্টা করে **না**: কারণ সহ source-টাকে `failed` চিহ্ন দেয়।

**9. আগে commit, পরে enqueue।** সারি জমা হওয়ার আগে job শুরু হলে worker কিছুই পায় না। আর commit হলো কিন্তু Redis নেই? তখন সারিটা চিরকাল অপেক্ষা করে। Kothok এটা ধরে `failed` চিহ্ন দেয়। বড় সিস্টেমে থাকে **outbox**: একই transaction-এ job লেখা হয় PostgreSQL-এ, আরেকটা প্রোগ্রাম সেটা queue-তে নেয়।

**10. Cache-এর হুড়োহুড়ি।** জনপ্রিয় একটা উত্তরের সময় শেষ, আর একই মুহূর্তে 200 জন জিজ্ঞেস করে। 200টাই ধীর কাজটা শুরু করে। সমাধান: একজন হিসাব করুক, বাকিরা একটু অপেক্ষা করুক, বা প্রতিটা key-র শেষ সময় একটু আলাদা দিন।

**11. আবারও একটা thread।** Redis কমান্ড চালায় একটার পর একটা। প্রতিটায় microsecond লাগে, তাই সমস্যা নেই। কিন্তু `KEYS *` সব দেখে আর বাকি সবাইকে থামায়। ছোট ধাপে `SCAN` ব্যবহার করুন।

**12. অবিভাজ্য গণনা।** Rate limit-এ "পড়ো, এক যোগ করো, লেখো" ভুল: দুজন একই সংখ্যা পড়ে। `INCR` এক ধাপে করে, মাঝখানে কেউ ঢুকতে পারে না।

**13. Redis disk-এ, না disk ছাড়া।** Redis মাঝে মাঝে ছবি (RDB) বা প্রতিটা কমান্ড (AOF) জমা রাখতে পারে। Kothok cache হারাতে পারে, কিন্তু job রাখতে চায়, তাই তার Compose ফাইল Redis চালু করে `--appendonly yes` আর একটা volume দিয়ে। Restart-এর পরেও job থাকে। তবু এটা backup নয়।

## Kothok-এ কোথায়

- Interface-এর পেছনে queue, test-এর জন্য নকল সহ: [queue.py](../../../kothok/backend/app/core/queue.py)
- Worker-এর setting: [worker.py](../../../kothok/backend/app/worker.py)
- চার ধাপের job: [jobs.py](../../../kothok/backend/app/modules/sources/jobs.py)

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g08 -->

## অনুশীলন

- 🟢 `redis-cli`-তে 5 সেকেন্ডের একটা key রাখুন, `TTL code` দিয়ে দেখুন, অপেক্ষা করুন, আবার `GET` করুন।
- 🟡 Lab `cache` আর `jobs`:

```bash
python3 practice/check.py jobs
```

- 🔴 mini-kothok-এ একটা source যোগ করুন, আর মাঝপথে `docker compose kill worker` দিয়ে worker থামান। আবার চালু করুন। Job-টার কী হয়, আর chunk কি দুবার আছে?

## নিজেকে যাচাই করুন

<details><summary>দুর্ঘটনায় Redis খালি। Kothok কী হারাল?</summary>

জমানো উত্তর, গণনা আর অপেক্ষায় থাকা job। কাস্টমারের কোনো তথ্য নয়। অপেক্ষায় থাকা source আবার চালু করতে হবে।
</details>
<details><summary>Worker-কে শুধু ফাইলের id পাঠাই কেন?</summary>

Redis-এর memory ছোট আর দামি, আর worker-এর এমনিতেই database থেকে সবচেয়ে নতুন অবস্থা পড়া উচিত।
</details>

## সারাংশ

Redis দ্রুত নোটপ্যাড: প্রতিটা মানের শেষ আছে, আর জরুরি কিছু শুধু সেখানে থাকে না। arq ধীর কাজ request থেকে সরায়। Job দুবার চলতে পারে, তাই এমনভাবে লিখুন যেন ক্ষতি না হয়।
