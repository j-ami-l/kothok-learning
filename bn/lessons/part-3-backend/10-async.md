# পাঠ 10: Async: না আটকে অপেক্ষা করা

**ফিচার:** F0-9 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 1: Kothok-এর জন্য যতটুকু Python লাগে](../../guides/g01-python.md)

## কী

**Async** কোড একটা প্রোগ্রামকে অপেক্ষার সময় অন্য কাজ করতে দেয়।

## কেন

Answer engine বেশিরভাগ সময় শুধু *অপেক্ষা* করে: database-এর জন্য (5 ms), মডেলের জন্য (400 ms), network-এর জন্য। একজনের অপেক্ষা যদি সবাইকে আটকে দিত, দশজন কাস্টমারকে একজনের পেছনে আরেকজন দাঁড়াতে হতো।

## ছবি: এক বাবুর্চি, অনেক হাঁড়ি

<!-- viz:10-race -->

```
 Blocking:   [pot A cooking....][pot B cooking....][pot C cooking....]   30 min
 Async:      [A start][B start][C start] ...wait together... [A][B][C]   10 min
```

একজন বাবুর্চি (একটা *thread*)। হাঁড়িগুলো নিজে নিজেই রান্না হয়। বাবুর্চিকে শুধু A হাঁড়ির দিকে তাকিয়ে দাঁড়িয়ে থাকা বন্ধ করতে হবে।

## ধাপে ধাপে

1. `async def f()` এমন একটা function বানায়, যেটা মাঝপথে থামতে পারে।
2. `await something` মানে: "আমাকে এখানে থামাও, অন্যরা কাজ করুক, ওটা তৈরি হলে আমাকে জাগিয়ো"।
3. **Event loop** হলো বাবুর্চির কাজের তালিকা। যে তৈরি, তাকে সে চালায়।

```python
async def answer():
    row = await conn.fetchrow("SELECT ...")   # others work while we wait
    return row["value"]
```

**একটার পর একটা:**

```python
a = await get_cache()      # 1 ms
b = await search()         # 15 ms      total 16 ms
```

**একসাথে:**

```python
a, b = await asyncio.gather(get_cache(), search())   # total 15 ms
```

**যে নিয়ম কখনো ভাঙবেন না:** async কোডের ভেতরে লম্বা *হিসাব* করবেন না। বড় PDF পড়তে CPU লাগে আর সেটা কখনো থামে না, তাই সবাই জমে যায়।

| কাজের ধরন | উদাহরণ | কী করবেন |
|---|---|---|
| অপেক্ষা | Database, HTTP, Redis | `await` |
| হিসাব (CPU) | PDF পড়া, chunk বানানো | Worker, সাথে `asyncio.to_thread` |

`time.sleep(5)` সবাইকে জমিয়ে দেয়। `await asyncio.sleep(5)` শুধু আপনাকে থামায়।

## Kothok-এ কোথায়

- API-তে আছে শুধু অপেক্ষার কাজ। ফাইল পড়া হয় worker-এ, `asyncio.to_thread`-এর ভেতরে: [jobs.py](../../../../kothok/backend/app/modules/sources/jobs.py)
- যে interface-গুলোকে সবাই `await` করে: [providers/base.py](../../../../kothok/backend/app/providers/base.py)
- Engine একসাথে কয়েকটা কাজ শুরু করে: [engine.py](../../../../kothok/backend/app/modules/answer_engine/engine.py)

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-10 -->

## অনুশীলন: lab `async`

- 🟢 `run_together`: তিনটা কাজ, একটা অপেক্ষা।
- 🟡 `with_time_limit`: হয় ফল, নয় বিকল্প। Reranker এই ভাবনাটাই ব্যবহার করে।
- 🔴 `first_good` আসলে [পাঠ 27](../part-6-latency/27-parallel.md)-এর জন্য। চাইলে এখনই চেষ্টা করুন।

```bash
python3 practice/check.py async
```

তারপর mini-kothok ভাঙুন: `app/main.py`-এর `health()`-এর ভেতরে `import time; time.sleep(5)` বসান, save করুন, এক tab-এ `/health` খুলুন আর অন্যটায় চ্যাট করুন। সবাই অপেক্ষা করছে। `git restore app/main.py` দিয়ে আগের মতো করুন।

## নিজেকে যাচাই করুন

<details><summary>Async কি একটা database query-কে দ্রুত করে?</summary>

না। এটা *অপেক্ষার* সময়টা অন্যদের কাজে লাগায়, বা কয়েকটা অপেক্ষাকে একসাথে চলতে দেয়।
</details>
<details><summary>শুধু অনেক thread ব্যবহার করলেই তো হয়?</summary>

Thread-ও চলে, কিন্তু প্রতিটার জন্য memory লাগে, আর ভাগ করা তথ্যের জন্য lock লাগে। হাজার হাজার ছোট অপেক্ষার জন্য async হালকা।
</details>

## সারাংশ

`await` মানে "আমি অপেক্ষা করছি, অন্যরা কাজ করুক"। অপেক্ষাগুলোকে একসাথে চলতে দিন। Event loop-এর ভেতরে কখনো ভারী CPU-র কাজ করবেন না।

**শূন্য থেকে গভীরে:** [গাইড 1: Kothok-এর জন্য যতটুকু Python লাগে](../../guides/g01-python.md) · [গাইড 4: FastAPI কেন দ্রুত, আর কখন নয়](../../guides/g04-fastapi-speed.md)
