# Guide 8: Redis and arq, zero to deep

**For:** beginners · **Kind:** measured on this laptop, 2026-12-23 · **Practice:** labs `cache` and `jobs`, mini-kothok

## What

**Redis** is a program that keeps small data in memory. It is very quick and very simple: a name, and a value. **arq** is a Python library that uses Redis as a **list of jobs** for background work.

## Why

PostgreSQL is the safe archive. Redis is the notepad on the desk. Some things must be quick and may be lost: a saved answer, a counter, a note "please read file 7".

## Picture

<!-- viz:g08-job -->

## Level 1: zero

**1. Try it.** Start the database experiment (`experiments/README.md`), then:

```bash
docker exec -it lab-redis redis-cli
```

```
SET greeting "hello"        OK
GET greeting                "hello"
SET code 1234 EX 10         gone after 10 seconds
INCR visits                 1, 2, 3 ...
```

**2. What Kothok uses it for.**

| Use | Redis tool | If Redis loses it |
|---|---|---|
| Job queue | sorted set | The source stays `pending`: the user can try again |
| Answer cache | text with an end time | We calculate the answer again |
| Rate limit | counter with an end time | Somebody may ask a few times more |

Everything important is in PostgreSQL. **Rule: if losing it hurts, it does not belong only in Redis.**

## Level 2: medium

**3. Every value needs an end.** `EX 3600` is the *TTL*, time to live. Without it, memory fills up. Then Redis must throw things away (`maxmemory-policy`) or refuse new ones.

**4. Good keys.** `kothok:ans:{workspace}:{release}:{hash}`: project, purpose, tenant, version, question. The workspace in the key stops one shop from seeing another shop's answer. The release makes old answers useless by themselves ([lesson 28](../lessons/part-6-latency/28-cache-facts-rerank.md)).

**5. Trips cost more than work.**

| Way | Time for 100 answers |
|---|---|
| One GET | 0.06 ms |
| 100 GETs, one by one | 5.9 ms |
| 100 GETs in one trip (*pipeline*) | 0.6 ms |

It is the same rule as N+1 in the database: **count the trips**.

**6. arq in three parts.**

```python
await pool.enqueue_job("ingest_file_job", workspace_id, source_id, _queue_name="ingest")   # the API

async def ingest_file_job(ctx, workspace_id, source_id): ...                               # the work

class IngestWorkerSettings:                                                                # the worker
    functions = [ingest_file_job, chunk_source_job]
    queue_name = "ingest"
    max_tries = 3
```

Only the **name** of the function and small values travel through Redis. Never send the file itself, only its id.

## Level 3: deep

**7. "At least once", never "exactly once".** A worker can die after the work and before it says "done". Then the job runs again. So a job must be **idempotent**: running twice gives the same result as once. Kothok replaces all pages of a source in one transaction. It does not add them a second time ([lesson 16](../lessons/part-4-knowledge/16-background-jobs.md)).

**8. Try again, but not at once.** `raise Retry(defer=2**job_try)` waits 2, then 4 seconds. The other side gets time to recover. A broken PDF will never become good, so Kothok does **not** try that again: it marks the source `failed` with a reason.

**9. First commit, then enqueue.** If the job starts before the row is saved, the worker finds nothing. And if the commit works but Redis is away? Then a row waits forever. Kothok catches this and marks it `failed`. Bigger systems use an **outbox**: the job is written into PostgreSQL in the same transaction, and another program moves it to the queue.

**10. The cache stampede.** A popular answer expires, and 200 people ask at the same moment. All 200 start the slow work. Repairs: let only one calculate while the others wait a moment, or give each key a slightly different end time.

**11. One thread again.** Redis runs commands one after another. Each needs microseconds, so that is fine. But `KEYS *` looks at everything and stops all others. Use `SCAN` in small steps.

**12. Atomic counters.** For a rate limit, "read, add one, write" is wrong: two people read the same number. `INCR` does it in one step that nobody can interrupt.

**13. Redis on or off the disk.** Redis can save snapshots (RDB) or every command (AOF). Kothok can lose its cache, but wants to keep jobs, so its Compose file starts Redis with `--appendonly yes` and a volume. After a restart the jobs are still there. It is still not a backup.

## In Kothok

- The queue behind an interface, with a fake for tests: [queue.py](../../kothok/backend/app/core/queue.py)
- The worker's settings: [worker.py](../../kothok/backend/app/worker.py)
- The job with its four steps: [jobs.py](../../kothok/backend/app/modules/sources/jobs.py)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g08 -->

## Practice

- 🟢 In `redis-cli`: set a key with 5 seconds, look with `TTL code`, wait, `GET` it again.
- 🟡 Labs `cache` and `jobs`:

```bash
python3 practice/check.py jobs
```

- 🔴 In mini-kothok: add a source, and stop the worker in the middle with `docker compose kill worker`. Start it again. What happens to the job, and are there double chunks?

## Check yourself

<details><summary>Redis is empty after an accident. What did Kothok lose?</summary>

Saved answers, counters and waiting jobs. No customer data. Sources that were waiting must be started again.
</details>
<details><summary>Why send only the id of a file to the worker?</summary>

Redis memory is small and expensive, and the worker should read the newest state from the database anyway.
</details>

## Summary

Redis is the quick notepad: every value has an end, and nothing important lives only there. arq moves slow work out of the request. Jobs can run twice, so write them so that this does no harm.
