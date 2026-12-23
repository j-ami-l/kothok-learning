# Lesson 27: Parallel work

**Feature:** F4-5 · 🧱 the code is in Kothok today

## What

The answer engine asks several helpers **at the same time** and uses the first good answer.

## Why

One after another, all waits are added. Together, you wait only for the slowest one you really need.

## Picture

<!-- viz:27-race -->

```
 One after another                       Parallel
 cache  █ 1                              cache  █ 1 ── hit? stop everything else
 facts   ███ 5                           facts  ███ 5 ── hit? stop
 embed      ██████████ 20                embed  ██████████ 20
 search               ██████ 15          search           ██████ 15
 total: 41 ms                            total: 35 ms, or 1 ms with a cache hit
```

The search needs the embedding, so it cannot start earlier. Parallel work is only possible where nothing is waiting for a result.

## Step by step

**1. Start all** that do not depend on each other: exact cache, fact lookup, embedding.

**2. Look in the order of trust, not of arrival.** First the cache (already verified), then facts (approved, exact), then the semantic cache, then search and model. If we simply took the fastest, the result could change from day to day.

**3. Cancel the losers.** After a cache hit, stop the others. Otherwise they still use the database.

**4. Always clean up**, also after an error:

```python
search_task = asyncio.create_task(search(question))
try:
    hit = await cache.get(key)
    if hit:
        return hit
    return await search_task
finally:
    search_task.cancel()      # harmless when it has already finished
```

Without `finally`, a failed request leaves tasks running in the background. That is a leak.

**5. A helper that fails is a miss.** If Redis is down, the engine writes a warning and continues with search. A tool for speed must never stop the answer.

**6. Voice starts even earlier.** Speech-to-text gives half-finished text while the customer is still talking. The engine starts to search with it (*speculative* work). If the final text means the same, the search is already done.

**7. One trip to the database.** Hybrid search is *one* SQL query, not two queries plus joining in Python. Each trip costs time, and more if the database is far.

## The cost

A cache hit throws away an embedding that was already started. We pay a little CPU to save waiting. On a small server, measure if that is still a good trade ([ADR-0011](../../../kothok/docs/03-decisions/adr/0011-parallel-answer-engine-cache-fact-lookup.md)).

## In Kothok

`stream_answer` in [engine.py](../../../kothok/backend/app/modules/answer_engine/engine.py): find the five `create_task` calls. Which two must wait for the embedding? Then find `_cancel_tasks`.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-27 -->

## Practice: lab `async` 🔴

`first_good`: the first useful result wins, the others are cancelled, and a failure counts as "no answer".

```bash
python3 practice/check.py async
```

🔴 In mini-kothok, stop Redis (`docker compose stop redis`) and ask a question. The answer fails! Real Kothok treats this as a miss. Repair `answer()` in [answers.py](../../mini-kothok/app/answers.py) so a broken cache is only a warning. Test it, then `docker compose start redis` and `docker compose restart worker`.

<details><summary>Hint</summary>

Put `cache.get` in a small function with `try/except`, and return `None` on an error. Do the same for `cache.put`. The rate limit in `chat.py` uses Redis too: should that one also fail open? Think about who would like it.
</details>

## Check yourself

<details><summary>Why not start the LLM at once, together with the search?</summary>

It needs the evidence as input. And most of the cost is there: every cancelled call may still cost money.
</details>

## Summary

Start independent work together, choose by trust, cancel what you don't need, and clean up in `finally`. A failed shortcut is a miss, never an error for the customer.

---

← [26 Measure first: p50, p95, budgets](../part-6-latency/26-measuring.md) · [Syllabus](../../SYLLABUS.md) · [28 Cache, fact lookup, reranker](../part-6-latency/28-cache-facts-rerank.md) →
