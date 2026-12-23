# Guide 4: Why FastAPI is fast, and when it is not

**For:** you read guides 2 and 3 · **Kind:** measured on this laptop, 2026-12-23 · **Practice:** the FastAPI experiment, lab `fastapi` 🔴

## What

This guide opens the machine: Uvicorn, ASGI, the event loop, and the thread pool. At the end you can say **why** an API is slow, and you can prove it.

## Why

FastAPI is called "fast". But one wrong line, `time.sleep` or a slow library in the wrong place, makes it 80 times slower for everybody. No error appears. You must know the rule.

## Picture

<!-- viz:g04-loop -->

## Level 1: zero

**1. Who does what?**

| Part | Job | Like in a restaurant |
|---|---|---|
| Uvicorn | Speaks HTTP with the network | the door |
| ASGI | The agreement between the two | the order form |
| Starlette | Routes, middleware, WebSockets | the hall |
| FastAPI | Input, dependencies, documentation | the waiter |
| Pydantic | Checks shapes, writes JSON (made in Rust) | quality control |

**2. One worker has one event loop.** One waiter for all tables. That works well because the waiter mostly waits for the kitchen, and serves other tables during that time ([lesson 10](../lessons/part-3-backend/10-async.md)).

## Level 2: medium

**3. `def` or `async def`? This is the most important choice.**

| You write | It runs | Good for |
|---|---|---|
| `async def` with `await` | in the event loop | database, Redis, HTTP with async libraries |
| `def` | in a **thread pool** with 40 threads | old libraries that block |
| `async def` with blocking code | in the event loop, and **blocks it** | nothing, never |

**4. The proof.** 100 people come at the same moment. Each needs a wait of 100 ms:

<!-- viz:g04-crowd -->

| Way | All 100 are finished after | A stranger asks `/health` meanwhile |
|---|---|---|
| `async def` + `await` | 118 ms | 2 ms |
| `def` in threads | 331 ms | 17 ms |
| `async def` + `time.sleep` | **10,147 ms** | **10,125 ms** |

How to read it:

- **Async:** all waits overlap.
- **Threads:** 40 at a time. 100 people need three rounds, so about 300 ms.
- **Blocking:** strictly one after another, 100 × 100 ms. Even `/health` waits 10 seconds. A health check would now say "this server is dead" and restart it.

**5. Heavy thinking blocks too.** Reading a PDF does not wait, it calculates. In Kothok this happens in the worker, and even there inside `asyncio.to_thread`: [jobs.py](../../kothok/backend/app/modules/sources/jobs.py).

## Level 3: deep

**6. ASGI is only a function.** Every ASGI program looks like this:

```python
async def app(scope, receive, send):
    # scope: method, path, headers     receive: the body in pieces     send: the answer in pieces
    await send({"type": "http.response.start", "status": 200, "headers": []})
    await send({"type": "http.response.body", "body": b"ok"})
```

Because `send` can be called many times, streaming and WebSockets are possible. The older agreement, WSGI (Flask, classic Django), returns one answer per call and holds a thread all the time.

**7. The price of comfort, measured.** One request after another, without a database:

| Address | p50 | What it adds |
|---|---|---|
| `/health` | 0.5 ms | the framework |
| `/deps/async` | 0.6 ms | three `async def` dependencies |
| `/deps/def` | 1.0 ms | three `def` dependencies: each takes a trip through the thread pool |
| `/list/plain` | 1.6 ms | 1000 rows as ready JSON |
| `/list/model` | 10.5 ms | 1000 rows, each built and checked as a Pydantic object |

Two lessons. A small `def` dependency is not free: if it only returns a value, write `async def`. And checking is cheap for 20 rows, but visible for 1000. The best repair is **pagination**: send 20 rows, not 1000.

**8. Look at Kothok with this knowledge.** `get_settings`, `get_file_storage` and `get_job_queue` in [router.py](../../kothok/backend/app/modules/sources/router.py) are `def`. So an upload makes a few small thread trips, together well under a millisecond. The database needs about 3 ms ([deep dive 1](../deep-dives/d1-how-fast-is-the-api.md)). So this is **not** worth a repair today. Measure, compare with the biggest block, then decide.

**9. More workers, more loops.** `uvicorn --workers 4` starts four processes. Each has its own loop, its own memory and its **own connection pool**: 4 × 15 = 60 database connections. PostgreSQL allows 100 by default. More workers help when the CPU is full. They do not help when the database is slow ([deep dive 2](../deep-dives/d2-many-people-at-once.md)).

**10. Backpressure.** When more requests come than the server can finish, the line grows and everyone waits longer. A good server says "no" early: rate limits (429), time limits for every outside call, and a maximum size. Kothok's reranker gets 120 ms and not one more.

**11. Uvicorn's helpers.** `uvicorn[standard]` installs `uvloop` (a faster event loop written in C) and `httptools` (a fast HTTP reader). You change nothing in your code.

## A checklist for a slow API

```
 /health slow too?  ── yes ─► the event loop is blocked: look for sync calls in async def
        │ no
 one route slow?  ──── yes ─► count its database trips, then EXPLAIN (guide 6)
        │ no
 slow only under load? ─ yes ─► pool too small, CPU full, or no limits
```

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g04 -->

## Practice

- 🟢 Run the measurement. Your numbers are different, the pattern is the same:

```bash
python3 fastapi/measure.py 100
```

- 🟡 Guess first: how long do 41 people need with `def`? And 40? Then measure both.
- 🔴 Do the third task of lab `fastapi`: write an ASGI app without any library. Then change `/wait/blocking` to use `await asyncio.to_thread(time.sleep, 0.1)` and measure again.

## Check yourself

<details><summary>Your only library for a bank's system is blocking. def or async def?</summary>

`def`, or `await asyncio.to_thread(...)` inside `async def`. Both move the blocking part away from the event loop.
</details>
<details><summary>Why did a stranger's /health wait 10 seconds?</summary>

One loop serves everybody. While `time.sleep` holds it, nothing else can run, not even the smallest answer.
</details>

## Summary

FastAPI is fast because one loop serves many waits. Keep the loop free: `await` for waiting, threads for blocking libraries, the worker for heavy thinking. Then measure before you repair.
