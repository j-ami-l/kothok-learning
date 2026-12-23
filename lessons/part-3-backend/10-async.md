# Lesson 10: Async: waiting without blocking

**Feature:** F0-9 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 1: The Python you need for Kothok](../../guides/g01-python.md)

## What

**Async** code lets one program do other work while it waits.

## Why

An answer engine mostly *waits*: for the database (5 ms), the model (400 ms), the network. If one customer's wait blocked everyone, ten customers would queue up behind each other.

## Picture: one cook, many pots

<!-- viz:10-race -->

```
 Blocking:   [pot A cooking....][pot B cooking....][pot C cooking....]   30 min
 Async:      [A start][B start][C start] ...wait together... [A][B][C]   10 min
```

One cook (one *thread*). The pots cook by themselves. The cook only needs to not stand and stare at pot A.

## Step by step

1. `async def f()` makes a function that can pause.
2. `await something` means: "pause me here, let others work, wake me when it is ready".
3. The **event loop** is the cook's to-do list. It runs whoever is ready.

```python
async def answer():
    row = await conn.fetchrow("SELECT ...")   # others work while we wait
    return row["value"]
```

**One after another:**

```python
a = await get_cache()      # 1 ms
b = await search()         # 15 ms      total 16 ms
```

**Together:**

```python
a, b = await asyncio.gather(get_cache(), search())   # total 15 ms
```

**The rule you must never break:** do not do long *thinking* inside async code. Reading a big PDF uses the CPU and never pauses, so everyone freezes.

| Kind of work | Example | Do this |
|---|---|---|
| Waiting | Database, HTTP, Redis | `await` |
| Thinking (CPU) | PDF parsing, chunking | Worker, plus `asyncio.to_thread` |

`time.sleep(5)` freezes everyone. `await asyncio.sleep(5)` pauses only you.

## In Kothok

- The API contains only waiting work. Parsing is in the worker, inside `asyncio.to_thread`: [jobs.py](../../../kothok/backend/app/modules/sources/jobs.py)
- The interfaces that everyone `await`s: [providers/base.py](../../../kothok/backend/app/providers/base.py)
- The engine starts several tasks at once: [engine.py](../../../kothok/backend/app/modules/answer_engine/engine.py)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-10 -->

## Practice: lab `async`

- 🟢 `run_together`: three jobs, one wait.
- 🟡 `with_time_limit`: a result or a plan B. The reranker uses this idea.
- 🔴 `first_good` is for [lesson 27](../part-6-latency/27-parallel.md). Try it now if you like.

```bash
python3 practice/check.py async
```

Then break mini-kothok: put `import time; time.sleep(5)` inside `health()` in `app/main.py`, save, open `/health` in one tab and chat in another. Everyone waits. Undo with `git restore app/main.py`.

## Check yourself

<details><summary>Does async make one database query faster?</summary>

No. It makes the *waiting* useful for others, or lets several waits overlap.
</details>
<details><summary>Why not simply use many threads?</summary>

Threads work too, but each costs memory, and shared data needs locks. For thousands of small waits, async is lighter.
</details>

## Summary

`await` means "I am waiting, others may work". Overlap your waits. Never do heavy CPU work in the event loop.

**Go deeper, from zero:** [Guide 1: The Python you need for Kothok](../../guides/g01-python.md) · [Guide 4: Why FastAPI is fast, and when it is not](../../guides/g04-fastapi-speed.md)

---

← [09 Kothok's Docker, line by line](../part-2-docker/09-kothok-docker-tour.md) · [Syllabus](../../SYLLABUS.md) · [11 The path of one request](../part-3-backend/11-request-path.md) →
