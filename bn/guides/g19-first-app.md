# গাইড 19: চার ধাপে নিজের প্রথম backend

**কার জন্য:** যিনি গাইড 1, 2 আর 18 পড়েছেন · **ধরন:** নিচের প্রতিটা উত্তর এই ল্যাপটপে সত্যিই ছাপা হয়েছে, 2026-12-23 · **অনুশীলন:** `first-app/` ফোল্ডার

## কী

আপনি ছোট একটা প্রোগ্রাম চারবার বানাবেন। প্রতিবার **একটা** টুল যোগ হবে, কারণ আগের ধাপে একটা সমস্যা ছিল। শেষে আপনার হাতে Kothok-এর মতোই গড়ন: **API, database, cache, worker**।

প্রোগ্রামটা দোকানের তথ্য মনে রাখে: `delivery` হলো `60 taka`।

## কেন

FastAPI, PostgreSQL, Redis আর Docker আলাদা আলাদা পড়া মানে বাক্য ছাড়া চারটা শব্দ শেখা। এখানে দেখবেন **প্রতিটা টুল কেন লাগে**, কারণ সমস্যাটা আগে নিজে টের পাবেন।

## ছবি

<!-- viz:g19-app -->

| ধাপ | কী যোগ করি | কারণ |
|---|---|---|
| 1 | Docker-এ FastAPI | উত্তর দেওয়ার মতো একটা প্রোগ্রাম চাই |
| 2 | PostgreSQL | Restart-এর পর সব ভুলে গিয়েছিল |
| 3 | Cache হিসেবে Redis | একই প্রশ্ন বারবার database-এ যায় |
| 4 | একটা worker (arq) | ধীর কাজের জন্য ভিজিটর যেন অপেক্ষা না করে |

## শুরু করার আগে

সব কমান্ড চলে `kothok-learning/first-app` ফোল্ডারে। একবারে একটা ধাপই চলে, সবসময় http://localhost:8400 ঠিকানায়। এই ফাইলগুলোর password শুধু শেখার জন্য।

`curl` হলো জানালা ছাড়া ব্রাউজার। এই কমান্ড একটা তথ্য **পাঠায়**। প্রতিটা ধাপে এটা লাগবে:

```bash
curl -s localhost:8400/facts -H 'content-type: application/json' -d '{"name": "delivery", "value": "60 taka"}'
```

আর এটা তথ্যটা **জিজ্ঞেস** করে:

```bash
curl -s localhost:8400/facts/delivery
```

## ধাপ 1: যে প্রোগ্রাম উত্তর দেয়

[step-1/main.py](../../first-app/step-1/main.py) খুলুন। মাত্র 23 লাইন। এটাই তার প্রাণ:

```python
facts: dict[str, str] = {}  # only in memory

@app.post("/facts", status_code=201)
async def save_fact(fact: FactIn) -> FactIn:
    facts[fact.name] = fact.value
    return fact
```

চালু করুন:

```bash
docker compose -f step-1/compose.yml up -d --build --wait
```

এবার জিজ্ঞেস করুন, পাঠান, আবার জিজ্ঞেস করুন:

```
 ask    {"detail":"I do not know that"}               404
 send   {"name":"delivery","value":"60 taka"}         201
 ask    {"name":"delivery","value":"60 taka"}         200
```

খালি নাম পাঠান। আপনি কোনো পরীক্ষা লেখেননি, তবু FastAPI **422** দেয় আর বলে `String should have at least 1 character`। এটা আসে `Field(min_length=1)` থেকে।

**এবার সমস্যাটা টের পান।** প্রোগ্রাম restart করে আবার জিজ্ঞেস করুন:

```bash
docker compose -f step-1/compose.yml restart api
```

```
 ask    {"detail":"I do not know that"}               404
```

তথ্যটা নেই। সেটা শুধু প্রোগ্রামের memory-তে ছিল।

## ধাপ 2: যে স্মৃতি থেকে যায়

আমরা PostgreSQL যোগ করি। [step-2/main.py](../../first-app/step-2/main.py) ধাপ 1-এর সাথে মেলান:

```bash
diff step-1/main.py step-2/main.py
```

তিনটা জিনিস নতুন:

1. [tables.sql](../../first-app/step-2/tables.sql)-এ **একটা টেবিল**। Volume খালি থাকলে PostgreSQL এই ফাইল একবার চালায়।
2. **একটা pool।** `lifespan` প্রোগ্রাম চালুর সময় কয়েকটা connection খোলে, আর শেষে বন্ধ করে। প্রতি প্রশ্নে নতুন connection খুললে ধীর হতো।
3. **Dictionary-র বদলে SQL।** `$1` আর `$2` হলো মানের জায়গা। ভিজিটরের লেখা কখনো নিজে SQL-এ জোড়া দেবেন না: *SQL injection* এভাবেই হয়।

```python
await app.state.db.execute(
    "INSERT INTO fact (name, value) VALUES ($1, $2)"
    " ON CONFLICT (name) DO UPDATE SET value = $2, changed_at = now()",
    fact.name, fact.value,
)
```

"ঢোকাও। নামটা আগে থেকে থাকলে মান বদলাও।"

```bash
docker compose -f step-2/compose.yml up -d --build --wait
```

তথ্যটা পাঠান। তারপর **সব container** মুছে আবার চালু করুন:

```bash
docker compose -f step-2/compose.yml down
```

নতুন করে চালুর পর:

```
 ask    {"name":"delivery","value":"60 taka"}         200
```

Container নতুন, কিন্তু `db-data` volume থেকে গেছে।

> **সত্যিকারের একটা ভুল।** এই গাইড লেখার সময় ধাপ 2 চালু হয়নি: `Exited (3)`। `docker compose logs api`-এর শেষ লাইনে লেখা ছিল `min_size is greater than max_size`। Pool শুরুতেই 10টা connection চেয়েছিল, অথচ অনুমতি ছিল সর্বোচ্চ 5টার। সমাধান `min_size=1`। আগে log-এর শেষ লাইন পড়ুন। উত্তর প্রায় সবসময় সেখানেই।

## ধাপ 3: দ্রুত একটা নোটপ্যাড

হাজার কাস্টমার ডেলিভারির দাম জিজ্ঞেস করে। উত্তর সবসময় একই। আমরা database-এর সামনে Redis বসাই। এই বুদ্ধির নাম **cache-aside**:

```python
saved = await app.state.redis.get(f"fact:{name}")
if saved is not None:
    return {"name": name, "value": saved, "from": "redis"}
value = await app.state.db.fetchval("SELECT value FROM fact WHERE name = $1", name)
...
await app.state.redis.set(f"fact:{name}", value, ex=KEEP_SECONDS)
```

আগে নোটপ্যাড দেখো। কিছু না থাকলে আর্কাইভে জিজ্ঞেস করো, আর 60 সেকেন্ডের জন্য লিখে রাখো।

```bash
docker compose -f step-3/compose.yml up -d --build --wait
```

```
 ask          60 taka    from: database
 ask again    60 taka    from: redis
 send 70 taka
 ask          70 taka    from: database      the old note was deleted
 ask again    70 taka    from: redis
```

এই ধাপের সবচেয়ে জরুরি লাইন `save_fact`-এ: `redis.delete(...)`। এটা না থাকলে কাস্টমার 60 সেকেন্ড পর্যন্ত **পুরোনো দাম** শুনত। Cache রাখা সহজ। কখন সেটা ভুল হয়ে গেছে, তা জানা কঠিন।

সত্যি কথা: এত ছোট টেবিলে database প্রায় Redis-এর মতোই দ্রুত। পেছনের কাজটা ধীর হলে তবেই cache কাজের। Kothok-এ সেটা একটা AI মডেল, যার কয়েকশো millisecond লাগে ([পাঠ 28](../lessons/part-6-latency/28-cache-facts-rerank.md))।

## ধাপ 4: ধীর কাজের জন্য একজন

একটা দোকান পুরো এক পাতা লেখা পাঠায়। পড়তে 3 সেকেন্ড লাগে (আমাদের প্রোগ্রাম শুধু অপেক্ষা করে, বড় PDF-এর অভিনয়)। ভিজিটর অপেক্ষা করবে কেন? তাই API শুধু একটা চিরকুট লেখে, আর **অন্য একটা প্রোগ্রাম** কাজটা করে:

```python
@app.post("/pages", status_code=202)
async def read_page_later(page: PageIn) -> dict[str, str]:
    job = await app.state.jobs.enqueue_job("read_page", page.text)
    return {"job": job.job_id, "status": "waiting"}
```

**202** মানে "নিয়েছি, কিন্তু এখনো শেষ হয়নি"। আসল কাজটা [worker.py](../../first-app/step-4/worker.py)-তে।

```bash
docker compose -f step-4/compose.yml up -d --build --wait
```

```bash
curl -s localhost:8400/pages -H 'content-type: application/json' -d '{"text": "delivery: 80 taka\nreturn: within 7 days"}'
```

```
 send the page     {"job":"684b...","status":"waiting"}    202, after 0.003 s
 ask at once       70 taka                                 the old answer
 ask after 4 s     80 taka                                 the worker has finished
```

**এবার ভাঙুন।** Worker থামান, আরেকটা পাতা পাঠান, তারপর worker আবার চালু করুন:

```bash
docker compose -f step-4/compose.yml stop worker
```

```bash
docker compose -f step-4/compose.yml start worker
```

দুই কমান্ডের মাঝখানে job Redis-এ অপেক্ষা করে। কিছুই হারায় না। চালু হলেই worker সেটা নেয়।

শেখার জন্য আমরা পাতার লেখাটাই Redis দিয়ে পাঠাই। Kothok পাঠায় শুধু ফাইলের **id** ([গাইড 8](g08-redis-arq.md))।

## আপনি কী বানালেন

| আপনার ছোট অ্যাপ | Kothok-এ | আরও জানুন |
|---|---|---|
| `main.py` | [main.py](../../../kothok/backend/app/main.py), সাথে router আর service | [পাঠ 11](../lessons/part-3-backend/11-request-path.md) |
| `tables.sql` | নম্বর দেওয়া migration | [পাঠ 12](../lessons/part-3-backend/12-database-migrations.md) |
| একটা দোকান | অনেক দোকান, database তাদের আলাদা রাখে | [পাঠ 13](../lessons/part-3-backend/13-tenant-isolation.md) |
| `read_page` | [jobs.py](../../../kothok/backend/app/modules/sources/jobs.py), retry সহ | [পাঠ 16](../lessons/part-4-knowledge/16-background-jobs.md) |
| `compose.yml` | [docker-compose.yml](../../../kothok/docker-compose.yml) | [পাঠ 09](../lessons/part-2-docker/09-kothok-docker-tour.md) |

এখনো যা নেই: sign-in, test, একাধিক দোকান, আর প্রশ্ন বোঝে এমন AI। পাঠগুলো ঠিক এগুলোই যোগ করে।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g19 -->

## অনুশীলন

- 🟢 ধাপ 4-এ নিজেই database-এর ভেতরে দেখুন। কোন কোন তথ্য আছে?

```bash
docker compose -f step-4/compose.yml exec db psql -U postgres -c 'SELECT * FROM fact'
```

- 🟡 `GET /facts` যোগ করুন, যেটা সব নাম সাজিয়ে ফেরত দেয়। তারপর http://localhost:8400/docs-এ সেটা খুঁজুন।
- 🔴 ধাপ 3-এ `redis.delete` লাইনটা মুছুন। আবার চালু করুন, দুবার জিজ্ঞেস করুন, নতুন দাম পাঠান, আবার জিজ্ঞেস করুন। কাস্টমার কী শোনে, আর কতক্ষণ? `git restore step-3/main.py` দিয়ে ঠিক করুন।

সব থামান আর এই ছোট অ্যাপের তথ্য মুছুন:

```bash
docker compose -f step-4/compose.yml down -v
```

## নিজেকে যাচাই করুন

<details><summary>Redis এক মিনিটের জন্য থামল। ধাপ 3-এ কী হয়?</summary>

জিজ্ঞেস করলে error আসে, কারণ প্রোগ্রাম সবসময় আগে Redis দেখে। ভালো প্রোগ্রাম এই error ধরে database-কে জিজ্ঞেস করে। Cache সাহায্য করবে, কখনো নিজে সমস্যার কারণ হবে না।
</details>
<details><summary>Worker কেন আলাদা container, API-র ভেতরের একটা function নয় কেন?</summary>

সে বড় PDF পড়লেও API দ্রুত থাকে। সে একা restart হতে পারে, আর কাজ বেশি হলে আরও worker চালু করা যায়।
</details>
<details><summary>চারটা প্রোগ্রামের কোনটা তথ্য হারালেও বড় ক্ষতি নেই?</summary>

Redis: জমানো উত্তর আবার বানানো যায়। API আর worker কোনো তথ্যই রাখে না। শুধু database কখনো কিছু হারাতে পারবে না।
</details>

## সারাংশ

API উত্তর দেয়, database মনে রাখে, Redis দ্রুত, worker ধৈর্যশীল, আর Docker সবাইকে একসাথে চালু করে। প্রতিটা টুল এসেছে একটা সমস্যার জন্য। সমস্যাটা বলতে পারলে টুলটাও বুঝেছেন।
