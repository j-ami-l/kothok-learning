# Guide 19: Build your first backend in four steps

**For:** you read guides 1, 2 and 18 · **Kind:** every answer below was really printed on this laptop, 2026-12-23 · **Practice:** the folder `first-app/`

## What

You build one tiny program four times. Each time you add **one** tool, because the step before had a problem. At the end you have the same shape as Kothok: **API, database, cache, worker**.

The program remembers facts of a shop: `delivery` is `60 taka`.

## Why

Reading about FastAPI, PostgreSQL, Redis and Docker one by one is like learning four words without a sentence. Here you see **why each tool is needed**, because you feel the problem first.

## Picture

<!-- viz:g19-app -->

| Step | We add | Because |
|---|---|---|
| 1 | FastAPI in Docker | We need a program that answers |
| 2 | PostgreSQL | After a restart, everything was forgotten |
| 3 | Redis as a cache | The same question goes to the database again and again |
| 4 | A worker (arq) | Slow work must not make the visitor wait |

## Before you start

All commands run in the folder `kothok-learning/first-app`. Only one step runs at a time, always on http://localhost:8400. The password in these files is only for learning.

`curl` is a browser without a window. This command **sends** a fact. You will use it in every step:

```bash
curl -s localhost:8400/facts -H 'content-type: application/json' -d '{"name": "delivery", "value": "60 taka"}'
```

And this one **asks** for it:

```bash
curl -s localhost:8400/facts/delivery
```

## Step 1: a program that answers

Open [step-1/main.py](../first-app/step-1/main.py). It has 23 lines. This is the heart:

```python
facts: dict[str, str] = {}  # only in memory

@app.post("/facts", status_code=201)
async def save_fact(fact: FactIn) -> FactIn:
    facts[fact.name] = fact.value
    return fact
```

Start it:

```bash
docker compose -f step-1/compose.yml up -d --build --wait
```

Now ask, send, and ask again:

```
 ask    {"detail":"I do not know that"}               404
 send   {"name":"delivery","value":"60 taka"}         201
 ask    {"name":"delivery","value":"60 taka"}         200
```

Send an empty name. You wrote no check, but FastAPI answers **422** and says `String should have at least 1 character`. That comes from `Field(min_length=1)`.

**Now feel the problem.** Restart the program and ask again:

```bash
docker compose -f step-1/compose.yml restart api
```

```
 ask    {"detail":"I do not know that"}               404
```

The fact is gone. It lived only in the memory of the program.

## Step 2: a memory that stays

We add PostgreSQL. Compare [step-2/main.py](../first-app/step-2/main.py) with step 1:

```bash
diff step-1/main.py step-2/main.py
```

Three things are new:

1. **A table** in [tables.sql](../first-app/step-2/tables.sql). PostgreSQL runs this file once, when its volume is empty.
2. **A pool.** `lifespan` opens a few connections when the program starts, and closes them at the end. Opening a connection for every question would be slow.
3. **SQL instead of a dictionary.** `$1` and `$2` are places for the values. Never glue a visitor's text into the SQL yourself: that is how *SQL injection* happens.

```python
await app.state.db.execute(
    "INSERT INTO fact (name, value) VALUES ($1, $2)"
    " ON CONFLICT (name) DO UPDATE SET value = $2, changed_at = now()",
    fact.name, fact.value,
)
```

"Put it in. If the name exists already, change the value."

```bash
docker compose -f step-2/compose.yml up -d --build --wait
```

Send the fact. Then delete **all containers** and start again:

```bash
docker compose -f step-2/compose.yml down
```

After the new start:

```
 ask    {"name":"delivery","value":"60 taka"}         200
```

The containers were new, but the volume `db-data` stayed.

> **A real mistake.** When this guide was written, step 2 did not start: `Exited (3)`. The last line of `docker compose logs api` said `min_size is greater than max_size`. The pool wanted 10 connections at the start, but at most 5 were allowed. The repair is `min_size=1`. Read the last line of the log first. It is nearly always the answer.

## Step 3: a quick notepad

A thousand customers ask for the delivery price. The answer is always the same. We put Redis in front of the database. This idea is called **cache-aside**:

```python
saved = await app.state.redis.get(f"fact:{name}")
if saved is not None:
    return {"name": name, "value": saved, "from": "redis"}
value = await app.state.db.fetchval("SELECT value FROM fact WHERE name = $1", name)
...
await app.state.redis.set(f"fact:{name}", value, ex=KEEP_SECONDS)
```

First look at the notepad. If nothing is there, ask the archive and write it down for 60 seconds.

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

The most important line of this step is in `save_fact`: `redis.delete(...)`. Without it, customers would hear the **old price** for up to 60 seconds. A cache is easy. Knowing when it is wrong is hard.

Honest words: with this tiny table the database is almost as quick as Redis. A cache is worth it when the work behind it is slow. In Kothok that is an AI model with hundreds of milliseconds ([lesson 28](../lessons/part-6-latency/28-cache-facts-rerank.md)).

## Step 4: someone for the slow work

A shop sends a whole page of text. Reading it takes 3 seconds (our program just waits, to play a big PDF). The visitor should not wait. So the API writes only a note, and **another program** does the work:

```python
@app.post("/pages", status_code=202)
async def read_page_later(page: PageIn) -> dict[str, str]:
    job = await app.state.jobs.enqueue_job("read_page", page.text)
    return {"job": job.job_id, "status": "waiting"}
```

**202** means "I took it, but it is not finished". The work itself is in [worker.py](../first-app/step-4/worker.py).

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

**Now break it.** Stop the worker, send another page, and start the worker again:

```bash
docker compose -f step-4/compose.yml stop worker
```

```bash
docker compose -f step-4/compose.yml start worker
```

Between the two commands the job waits in Redis. Nothing is lost. After the start, the worker takes it.

For learning, we send the page's text through Redis. Kothok sends only the **id** of the file ([guide 8](g08-redis-arq.md)).

## What you have built

| Your small app | In Kothok | Learn more |
|---|---|---|
| `main.py` | [main.py](../../kothok/backend/app/main.py) with routers and services | [Lesson 11](../lessons/part-3-backend/11-request-path.md) |
| `tables.sql` | Numbered migrations | [Lesson 12](../lessons/part-3-backend/12-database-migrations.md) |
| One shop | Many shops, kept apart by the database | [Lesson 13](../lessons/part-3-backend/13-tenant-isolation.md) |
| `read_page` | [jobs.py](../../kothok/backend/app/modules/sources/jobs.py) with retry | [Lesson 16](../lessons/part-4-knowledge/16-background-jobs.md) |
| `compose.yml` | [docker-compose.yml](../../kothok/docker-compose.yml) | [Lesson 09](../lessons/part-2-docker/09-kothok-docker-tour.md) |

What is still missing: sign-in, tests, more than one shop, and an AI that understands a question. That is what the lessons add.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g19 -->

## Practice

- 🟢 In step 4, look into the database yourself. Which facts are there?

```bash
docker compose -f step-4/compose.yml exec db psql -U postgres -c 'SELECT * FROM fact'
```

- 🟡 Add `GET /facts` that returns all names, sorted. Then find it in http://localhost:8400/docs.
- 🔴 In step 3, delete the line with `redis.delete`. Start again, ask twice, send a new price, and ask again. What does the customer hear, and for how long? Repair it with `git restore step-3/main.py`.

Stop everything and delete the data of this small app:

```bash
docker compose -f step-4/compose.yml down -v
```

## Check yourself

<details><summary>Redis stops for a minute. What happens in step 3?</summary>

Asking fails, because the program always looks into Redis first. A better program catches this error and asks the database. The cache should help, and never be the reason for a failure.
</details>
<details><summary>Why is the worker its own container and not a function inside the API?</summary>

If it reads a big PDF, the API stays quick. It can also restart alone, and you can start more workers when there is much work.
</details>
<details><summary>Which of the four programs may lose its data without a disaster?</summary>

Redis: a saved answer can be made again. The API and the worker keep no data at all. Only the database must never lose anything.
</details>

## Summary

The API answers, the database remembers, Redis is quick, the worker is patient, and Docker starts them together. Each tool came because of a problem. If you can say the problem, you understand the tool.
