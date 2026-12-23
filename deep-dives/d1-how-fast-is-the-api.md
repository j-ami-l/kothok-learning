# Deep dive 1: How fast is the API?

**Kind:** measured on the real Kothok code, 2026-12-23

## What

An **API request** is one question from the browser to the server, and its answer. Here we follow one request and count the milliseconds. One second has 1000 milliseconds (ms).

## Why

"The app is slow" is not a useful sentence. "The database part takes 3 of 4.5 ms" is. You can only repair what you can point at.

## Picture

<!-- viz:d1-path -->

## Step by step

**1. The connection.** Browser and server first say hello (TCP), and on the internet they also agree on encryption (TLS). This costs whole round trips. So the browser keeps the line open and uses it again: **keep-alive**.

**2. The gates.** CORS, CSRF and the request ID run first. They are only small checks in memory.

**3. The router and the session.** FastAPI finds the right function. The cookie tells it who you are.

**4. The database.** This is usually the biggest part. In Kothok one list request does several small things:

| Trip to the database | Why |
|---|---|
| "Are you still alive?" (`pool_pre_ping`) | A dead connection must not break a customer's request |
| `set_config(...)` for the workspace | RLS shows only your rows ([lesson 13](../lessons/part-3-backend/13-tenant-isolation.md)) |
| The real `SELECT` | The data you asked for |

**5. The answer.** Pydantic checks the shape and writes JSON.

## Real numbers

I started a separate copy of Kothok with its demo data, and asked each address 300 times, one after another:

<!-- viz:d1-numbers -->

| Address | p50 | p95 | What it needs |
|---|---|---|---|
| `/health` | 1.4 ms | 1.9 ms | Nothing: this is the price of the framework itself |
| `/api/v1/auth/me` | 1.7 ms | 2.2 ms | The signed development cookie, no list |
| `/api/v1/agents/versions` | 3.6 ms | 5.9 ms | Database |
| `/api/v1/sources` | 4.5 ms | 6.2 ms | Database |

How to read it:

- `/sources` minus `/health` is about **3 ms**. That is roughly the price of the database work.
- The first `/sources` requests were much slower: p95 was **40 ms** in the first 20. The connections were still being opened. This is a **cold start**.
- With a **new** connection for every request, `/health` took 3.2 ms instead of 1.4. So keep-alive saves more than half, even on one laptop.

**Honest limits:** client and server were on the same laptop, and the demo shop is almost empty. On the internet you add the network: a trip Dhaka to Singapore and back is often 50 to 80 ms, much more than all our code.

## What this teaches

```
 our code            ▏ 1.4 ms
 + database          ▎ 4.5 ms
 + network to Asia   ███████ 50-80 ms
 + language model    ████████████████████████████████████ 400 ms
```

So Kothok does not fight for one millisecond of Python. It fights for **fewer round trips** and **fewer model calls**. That is [lesson 27](../lessons/part-6-latency/27-parallel.md) and [lesson 28](../lessons/part-6-latency/28-cache-facts-rerank.md).

## In Kothok

- The gates and routers: [main.py](../../kothok/backend/app/main.py)
- The database connection and workspace rule: [db.py](../../kothok/backend/app/core/db.py)
- The target: dashboard requests under 500 ms at p95 (NFR-P-05 in the [SRS](../../kothok/docs/01-requirements/srs.md))

## Practice

- 🟢 Start Kothok (`make up`), open http://localhost:3000/bn/sources, press F12 and choose **Network**. Click one request, then **Timing**. Find "Waiting for server response".
- 🟡 Measure `/health` ten times. Is the first one slower?

```bash
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null -w '%{time_total}\n' http://localhost:8000/health; done
```

- 🔴 A page needs three lists. Each takes 5 ms on the server and 60 ms on the network. How long does it take one after another? How long at the same time? (195 ms and about 65 ms.)

## Check yourself

<details><summary>Why is the first request after a start so slow?</summary>

Connections to the database must be opened, and code and data are not yet in memory. Later requests use what is already there.
</details>

<details><summary>Would rewriting the API in a faster language help the chat customer?</summary>

Almost not. A few ms of 500 or more are ours. The model and the network are the big blocks.
</details>

## Summary

One request costs about 1.4 ms in the framework and about 3 ms more with the database. Keep connections open, make few round trips, and look at the biggest block first.
