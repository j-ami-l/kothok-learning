# Lesson 16: Background jobs

**Feature:** F2-3 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 8: Redis and arq, zero to deep](../../guides/g08-redis-arq.md)

## What

A **background job** is work done later by another program, the **worker**.

## Why

Reading a PDF can take a minute. A browser request should take under half a second. So the API says "I got it" at once, and the worker does the slow part.

## Picture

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

## Step by step: rules for good jobs

**1. The job carries ids, not data.** `ingest_source(workspace_id, source_id)`. The worker reads fresh data, and opens its own `tenant_session`.

**2. Idempotent.** *Running it twice gives the same result as once.* This matters because a worker can crash after the work but before saying "finished", so the queue gives the job out again.

```
 Bad:   INSERT chunks                     twice ─► double chunks
 Good:  DELETE old, then INSERT, in one transaction   twice ─► same chunks
```

**3. Two kinds of failure.**

| Failure | Try again? |
|---|---|
| Storage did not answer | Yes: wait 2 s, then 4 s, then 8 s |
| The PDF is broken | No, it will always be broken. Tell the user why |

Waiting longer each time is called **backoff**. It gives a sick service time to recover.

**4. Always reach an end.** `done` or `failed`, with a reason a person can read. Never `processing` forever.

**5. CPU work in a thread.** `asyncio.to_thread(parse, data)` keeps the worker's event loop alive ([lesson 10](../part-3-backend/10-async.md)).

**6. Don't destroy reviewed work.** If a person already approved chunks, the job must not replace them silently.

## Why arq?

It is small, made for async Python, and uses the Redis we already have. Celery is bigger and grew up in a sync world. The risk we accept: arq gets only maintenance now, so jobs stay plain functions that are easy to move ([ADR-0014](../../../kothok/docs/03-decisions/adr/0014-arq-background-jobs.md)).

The finished product has separate queues: `ingest`, `extract`, `embed`, `tests`, `grade`. A big test run then cannot block a small upload.

## In Kothok

[jobs.py](../../../kothok/backend/app/modules/sources/jobs.py) · [worker.py](../../../kothok/backend/app/worker.py) · [queue.py](../../../kothok/backend/app/core/queue.py)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-16 -->

## Practice: lab `jobs` and mini step 3

- 🟢 `wait_seconds` · 🟡 `save_chunks` · 🔴 `run_job`

```bash
python3 practice/check.py jobs
```

Then in mini-kothok, watch a job live. In one terminal run `docker compose logs -f worker`, and add a source in the browser.

🔴 Read [app/worker.py](../../mini-kothok/app/worker.py). Find the line that makes it idempotent. Remove it, add a source, and run the same job a second time. What do you see in the `chunk` table?

## Check yourself

<details><summary>Why save status "pending" before putting the job in the queue?</summary>

The worker can be faster than you think. If the row does not exist yet, the job finds nothing.
</details>

## Summary

Slow work goes to a worker through a queue. Good jobs carry ids, can run twice safely, retry only what can heal, and always finish with a clear status.

**Go deeper, from zero:** [Guide 8: Redis and arq, zero to deep](../../guides/g08-redis-arq.md)

---

← [15 Uploads and file storage](../part-4-knowledge/15-uploads-storage.md) · [Syllabus](../../SYLLABUS.md) · [17 Parsing and Bangla text](../part-4-knowledge/17-parsing-bangla.md) →
