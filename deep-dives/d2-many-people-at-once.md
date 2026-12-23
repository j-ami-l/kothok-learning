# Deep dive 2: Many people at once (load)

**Kind:** measured on the real Kothok code, 2026-12-23

## What

**Latency** is how long *one* person waits. **Throughput** is how many requests are finished per second. **Load** is how many people ask at the same time. When load grows, first throughput grows. Then it stops growing, and latency explodes.

## Why

A system can be fast for you alone and terrible for 100 people. You must know where your limit is *before* your customers find it.

## Picture

<!-- viz:d2-queue -->

Try it: move the slider from 5 to 40 people and watch the waiting line.

## Real numbers

The same request, `/api/v1/sources`, 600 times, with more and more people at once:

<!-- viz:d2-chart -->

| People at once | p50 | p95 | Finished per second |
|---|---|---|---|
| 1 | 4.5 ms | 6 ms | 213 |
| 5 | 8 ms | 13 ms | **540** |
| 20 | 34 ms | 56 ms | 537 |
| 50 | 80 ms | 360 ms | 402 |
| 100 | 429 ms | 3116 ms | 109 |

How to read it:

1. **From 1 to 5** people: more work is done, and nobody feels it much.
2. **From 5 to 20**: throughput stays at about 540. The server is **full**. New people only make the line longer: latency becomes four times bigger.
3. **At 100**: it does *less* work than before. The machine is busy with waiting and switching. This is called **collapse**.

**Honest limits:** the test program ran on the same laptop and also used its CPU, so the last rows look worse than on a separate machine. The *shape* of the curve is the lesson, not the exact number.

## Step by step: where does the line form?

**1. One Python process.** Kothok starts one API process. Python code runs on one CPU core at a time. Waiting is free in async code ([lesson 10](../lessons/part-3-backend/10-async.md)), but computing is not.

**2. The connection pool.** Opening a database connection is slow, so the app keeps some open and lends them out, like library books. Kothok uses the standard size of SQLAlchemy: **5 fixed and 10 extra, so 15** at most. Person 16 waits for a book to come back.

**3. A small rule for every line** (Little's law):

```
 people inside  =  finished per second  ×  seconds each one stays
      20        =         540           ×       0.037
```

You can use it to check a measurement. If the three numbers don't fit, one of them is wrong.

## What to do when it is full

| Idea | Helps when | Costs |
|---|---|---|
| Do less work (cache, one query instead of five) | Always try this first | Thinking |
| More API processes (`--workers 2`) | CPU is the limit | Memory: about 135 MB each |
| Bigger pool | The database is bored and people wait for a connection | More work for the database |
| Say no politely: 429 | Somebody asks too often | A few people must wait |
| Move slow work to the worker | Uploads, crawling, test runs | Status must be shown |

Change **one** thing, then measure again.

## In Kothok

- Target: at least **10 chats and 3 voice calls** at the same time (NFR-P-07 in the [SRS](../../kothok/docs/01-requirements/srs.md))
- `create_engine` in [db.py](../../kothok/backend/app/core/db.py) sets no pool size, so the standard is used
- The load test before release: [lesson 44](../lessons/part-9-ship/44-operations.md)

A chat is mostly *waiting for the model*, so 10 chats are light work for this server. That is why one small VPS is enough.

## Practice

- 🟢 In the simulation, find the smallest number of people where a line appears.
- 🟡 Use Little's law: 200 requests per second, each stays 50 ms. How many are inside? (10)
- 🔴 In mini-kothok, set `--workers 2` for the API and run `bench.py` before and after. Does one person become faster? Why not?

## Check yourself

<details><summary>Throughput stays the same but latency grows. What is happening?</summary>

The system is full. New requests only wait in line.
</details>

<details><summary>Why is a very big connection pool not a good idea?</summary>

All these queries then fight for the same disk and CPU inside the database. The line has only moved to a worse place.
</details>

## Summary

Latency is for one person, throughput is for all. Up to the limit, more people cost little. After the limit, everybody waits. Measure where your limit is, and stay well below it.
