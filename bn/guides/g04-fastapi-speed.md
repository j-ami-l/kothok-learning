# গাইড 4: FastAPI কেন দ্রুত, আর কখন নয়

**কার জন্য:** আপনি গাইড 2 আর 3 পড়েছেন · **ধরন:** এই ল্যাপটপে মাপা, 2026-12-23 · **অনুশীলন:** FastAPI-র experiment, lab `fastapi` 🔴

## কী

এই গাইড যন্ত্রটা খুলে দেখায়: Uvicorn, ASGI, event loop আর thread pool। শেষে আপনি বলতে পারবেন API **কেন** ধীর, আর সেটা প্রমাণও করতে পারবেন।

## কেন

সবাই বলে FastAPI "fast"। কিন্তু একটা ভুল লাইন, `time.sleep` বা ভুল জায়গায় ধীর একটা library, এটাকে সবার জন্য 80 গুণ ধীর করে দেয়। কোনো error দেখা যায় না। তাই নিয়মটা জানতে হবে।

## ছবি

<!-- viz:g04-loop -->

## ধাপ 1: শূন্য

**1. কে কী করে?**

| অংশ | কাজ | রেস্টুরেন্টে যেমন |
|---|---|---|
| Uvicorn | Network-এর সাথে HTTP-তে কথা বলে | দরজা |
| ASGI | দুজনের মধ্যে চুক্তি | অর্ডারের ফর্ম |
| Starlette | Route, middleware, WebSocket | হলঘর |
| FastAPI | Input, dependency, documentation | ওয়েটার |
| Pydantic | গঠন যাচাই, JSON লেখা (Rust-এ বানানো) | মান যাচাই |

**2. একটা worker-এর একটাই event loop।** সব টেবিলের জন্য একজন ওয়েটার। এতে কাজ চলে, কারণ ওয়েটার বেশিরভাগ সময় রান্নাঘরের অপেক্ষায় থাকে, আর তখন অন্য টেবিলে যায় ([পাঠ 10](../lessons/part-3-backend/10-async.md))।

## ধাপ 2: মাঝারি

**3. `def` না `async def`? সবচেয়ে জরুরি বাছাই এটাই।**

| আপনি লেখেন | চলে কোথায় | কিসের জন্য ভালো |
|---|---|---|
| `await` সহ `async def` | event loop-এ | database, Redis, async library দিয়ে HTTP |
| `def` | 40টা thread-এর **thread pool**-এ | পুরোনো library, যেগুলো আটকে রাখে |
| আটকে রাখা কোড সহ `async def` | event loop-এ, আর **সেটা আটকে দেয়** | কিছুর জন্যই নয়, কখনোই না |

**4. প্রমাণ।** একই মুহূর্তে 100 জন আসে। প্রত্যেকের 100 ms অপেক্ষা লাগে:

<!-- viz:g04-crowd -->

| উপায় | 100 জনেরই শেষ হয় | এদিকে অচেনা একজন `/health` চায় |
|---|---|---|
| `async def` + `await` | 118 ms | 2 ms |
| Thread-এ `def` | 331 ms | 17 ms |
| `async def` + `time.sleep` | **10,147 ms** | **10,125 ms** |

কীভাবে পড়বেন:

- **Async:** সব অপেক্ষা একসাথে চলে।
- **Thread:** একবারে 40 জন। 100 জনের তিন দফা লাগে, তাই প্রায় 300 ms।
- **আটকে রাখা:** একদম একজনের পর একজন, 100 × 100 ms। `/health`-ও 10 সেকেন্ড অপেক্ষা করে। Health check তখন বলবে "এই সার্ভার মরে গেছে" আর আবার চালু করবে।

**5. ভারী চিন্তাও আটকায়।** PDF পড়া অপেক্ষা নয়, হিসাব। Kothok-এ এটা হয় worker-এ, আর সেখানেও `asyncio.to_thread`-এর ভেতরে: [jobs.py](../../../kothok/backend/app/modules/sources/jobs.py)।

## ধাপ 3: গভীর

**6. ASGI শুধু একটা function।** প্রতিটা ASGI প্রোগ্রাম দেখতে এমন:

```python
async def app(scope, receive, send):
    # scope: method, path, headers     receive: the body in pieces     send: the answer in pieces
    await send({"type": "http.response.start", "status": 200, "headers": []})
    await send({"type": "http.response.body", "body": b"ok"})
```

`send` বারবার ডাকা যায়, তাই streaming আর WebSocket সম্ভব। পুরোনো চুক্তি WSGI (Flask, আগের Django) প্রতি call-এ একটা উত্তর দেয়, আর পুরো সময় একটা thread ধরে রাখে।

**7. আরামের দাম, মাপা।** একটার পর একটা request, database ছাড়া:

| ঠিকানা | p50 | কী যোগ হয় |
|---|---|---|
| `/health` | 0.5 ms | framework |
| `/deps/async` | 0.6 ms | তিনটা `async def` dependency |
| `/deps/def` | 1.0 ms | তিনটা `def` dependency: প্রতিটা thread pool ঘুরে আসে |
| `/list/plain` | 1.6 ms | তৈরি JSON হিসেবে 1000 সারি |
| `/list/model` | 10.5 ms | 1000 সারি, প্রতিটা Pydantic object হিসেবে বানানো আর যাচাই করা |

শেখার দুটো জিনিস। ছোট একটা `def` dependency বিনামূল্যে নয়: শুধু একটা মান ফেরত দিলে `async def` লিখুন। আর 20 সারির যাচাই সস্তা, 1000 সারির চোখে পড়ে। সেরা সমাধান **pagination**: 1000 নয়, 20 সারি পাঠান।

**8. এই জ্ঞান নিয়ে Kothok দেখুন।** [router.py](../../../kothok/backend/app/modules/sources/router.py)-তে `get_settings`, `get_file_storage` আর `get_job_queue` হলো `def`। তাই একটা upload-এ কয়েকটা ছোট thread-যাত্রা হয়, সব মিলে এক millisecond-এর অনেক কম। Database-এর লাগে প্রায় 3 ms ([গভীরে 1](../deep-dives/d1-how-fast-is-the-api.md))। তাই আজ এটা ঠিক করার **দরকার নেই**। মাপুন, সবচেয়ে বড় অংশের সাথে মেলান, তারপর সিদ্ধান্ত নিন।

**9. Worker বাড়লে loop-ও বাড়ে।** `uvicorn --workers 4` চারটা process চালু করে। প্রতিটার নিজের loop, নিজের memory, আর **নিজের connection pool**: 4 × 15 = 60টা database connection। PostgreSQL এমনিতে 100টা দেয়। CPU ভরে গেলে বেশি worker কাজে লাগে। Database ধীর হলে লাগে না ([গভীরে 2](../deep-dives/d2-many-people-at-once.md))।

**10. Backpressure.** সার্ভার যত শেষ করতে পারে তার চেয়ে বেশি request এলে সারি বাড়ে, সবার অপেক্ষা বাড়ে। ভালো সার্ভার আগেই "না" বলে: rate limit (429), বাইরের প্রতিটা call-এ সময়সীমা, আর সর্বোচ্চ আকার। Kothok-এর reranker পায় 120 ms, একটুও বেশি নয়।

**11. Uvicorn-এর সাহায্যকারীরা।** `uvicorn[standard]` সাথে আনে `uvloop` (C-তে লেখা দ্রুত event loop) আর `httptools` (দ্রুত HTTP পাঠক)। আপনার কোডে কিছু বদলাতে হয় না।

## ধীর API-র জন্য checklist

```
 /health slow too?  ── yes ─► the event loop is blocked: look for sync calls in async def
        │ no
 one route slow?  ──── yes ─► count its database trips, then EXPLAIN (guide 6)
        │ no
 slow only under load? ─ yes ─► pool too small, CPU full, or no limits
```

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g04 -->

## অনুশীলন

- 🟢 মাপটা চালান। আপনার সংখ্যা আলাদা হবে, ধরনটা এক:

```bash
python3 fastapi/measure.py 100
```

- 🟡 আগে আন্দাজ করুন: `def` দিয়ে 41 জনের কত সময় লাগে? আর 40 জনের? তারপর দুটোই মাপুন।
- 🔴 Lab `fastapi`-র তৃতীয় কাজ: কোনো library ছাড়া একটা ASGI app লিখুন। তারপর `/wait/blocking`-এ `await asyncio.to_thread(time.sleep, 0.1)` দিয়ে আবার মাপুন।

## নিজেকে যাচাই করুন

<details><summary>ব্যাংকের সিস্টেমের একমাত্র library আটকে রাখে। def না async def?</summary>

`def`, অথবা `async def`-এর ভেতরে `await asyncio.to_thread(...)`। দুটোই আটকে রাখা অংশকে event loop থেকে সরায়।
</details>
<details><summary>অচেনা একজনের /health কেন 10 সেকেন্ড অপেক্ষা করল?</summary>

একটা loop সবার কাজ করে। `time.sleep` যতক্ষণ ধরে রাখে, আর কিছুই চলতে পারে না, সবচেয়ে ছোট উত্তরটাও না।
</details>

## সারাংশ

FastAPI দ্রুত, কারণ একটা loop অনেক অপেক্ষা সামলায়। Loop ফাঁকা রাখুন: অপেক্ষার জন্য `await`, আটকে রাখা library-র জন্য thread, ভারী চিন্তার জন্য worker। তারপর ঠিক করার আগে মাপুন।
