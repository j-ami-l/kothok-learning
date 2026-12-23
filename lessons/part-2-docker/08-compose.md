# Lesson 08: Docker Compose

**Feature:** F0-2 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 18: Docker, zero to deep](../../guides/g18-docker.md)

## What

**Docker Compose** starts many containers together from one file, `compose.yml`.

## Why

Kothok needs a database, Redis, storage, API, worker and frontend. Starting six programs by hand, in the right order, with the right settings, every morning? No. One command.

## Picture: mini-kothok's start order

<!-- viz:08 -->

```
 db ──healthy──► migrate ──finished OK──┬──► api ──healthy──► ready
                                        └──► worker
 redis ──healthy────────────────────────┘
```

## Step by step: the parts of the file

Open [compose.yml](../../mini-kothok/compose.yml) next to this lesson.

**1. Services.** Each one is a container. Its name is also its **address** inside Compose's private network.

```
 From inside a container:   db:5432            (service name, inner port)
 From your laptop:          localhost:55432    (mapped port)
```

Inside the api container, `localhost` means *the api container itself*. Using `localhost` for the database there is the most common beginner mistake.

**2. Environment.** Settings come from outside the code. `${APP_PASSWORD:?copy .env.example to .env}` means: stop with this message if it is missing. That is better than starting with an empty password.

**3. Healthcheck.** "Started" is not "ready". The database process starts in a moment but needs seconds before it accepts connections. A healthcheck asks again and again: *are you ready?*

**4. depends_on with a condition.**

| Condition | Waits until |
|---|---|
| `service_healthy` | The healthcheck passes |
| `service_completed_successfully` | A one-time job ended without an error |

**5. Volumes** keep data. **mem_limit** stops one container from eating all memory.

**6. Two files.** Compose joins `compose.yml` with `compose.override.yml` by itself. The base file is the same everywhere. The override file is only for laptops: open ports and hot reload (the program restarts when you save).

## A trap that is easy to miss

PostgreSQL's image starts a **temporary** server while it runs your init scripts, and then restarts. A healthcheck through the local socket says "ready" too early. Our check uses `-h 127.0.0.1` because the temporary server does not listen there. Kothok has the same line for the same reason.

## Do it: mini step 2

```bash
docker compose up -d --build --wait api worker demo-site
```

```bash
docker compose logs migrate
```

```bash
docker compose exec api python -c "import socket; print(socket.gethostbyname('db'))"
```

The last one shows that the name `db` becomes an inner address.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-08 -->

## Practice

- 🟢 Stop Redis with `docker compose stop redis`. Ask for `/health`, then try the chat. What still works? Repair it: `docker compose start redis`, then `docker compose restart worker`. (On a laptop the worker does not come back by itself. [Lesson 44](../part-9-ship/44-operations.md) explains it.)
- 🟡 Rename `.env` to `.env.off` and run `docker compose config`. Read the message. Rename it back.
- 🔴 In `compose.yml`, remove the `depends_on` block of `api` and start from an empty database: `docker compose down -v`, then `up`. What happens, and which other line in the file still repairs it? (Hint: `restart`.) Restore with `git restore compose.yml`.

`down -v` deletes mini-kothok's data only. **Never** practise it in the real `kothok` folder.

## Check yourself

<details><summary>Why is migrate a separate container and not part of api's start?</summary>

In production there may be several api copies. Each would try to change the database at the same time. One job, once, before them all.
</details>

## Summary

Compose describes the whole system in one file: services, settings, health, order and storage. Service names are addresses. Ready is more than started.

**Go deeper, from zero:** [Guide 18: Docker, zero to deep](../../guides/g18-docker.md) · [Guide 19: Build your first backend in four steps](../../guides/g19-first-app.md)

---

← [07 Docker basics](../part-2-docker/07-docker-basics.md) · [Syllabus](../../SYLLABUS.md) · [09 Kothok's Docker, line by line](../part-2-docker/09-kothok-docker-tour.md) →
