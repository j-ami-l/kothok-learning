# Lesson 09: Kothok's Docker, line by line

**Feature:** F0-2 · 🧱 the code is in Kothok today

## What

A guided walk through Kothok's **real** Docker files. You already know every idea from lessons 07 and 08. Now see them at full size.

## Why

This is the file you will open when "it does not start". Knowing it saves hours.

## Picture

<!-- viz:09 -->

```
                        your laptop (127.0.0.1)
      3000            8000          5432      6379        8333
       │               │             │         │           │
 ┌─────▼────┐   ┌──────▼───┐   ┌─────▼──┐ ┌────▼───┐ ┌─────▼─────┐
 │ frontend │──►│   api    │──►│   db   │ │ redis  │ │ seaweedfs │
 │ Next.js  │   │ FastAPI  │   │ pg17 + │ │ queue, │ │ files, S3 │
 └──────────┘   └──────────┘   │ vector │ │ cache  │ └─────▲─────┘
                ┌──────────┐   └────▲───┘ └────▲───┘       │
                │  worker  │────────┴──────────┴───────────┘
                └──────────┘
   profile "tools": storage-check, backend (only when you call them)
```

## Step by step

Open [docker-compose.yml](../../../kothok/docker-compose.yml) and [docker-compose.override.yml](../../../kothok/docker-compose.override.yml).

| Service | Why it exists | Look at this |
|---|---|---|
| `db` | All business data, plus vectors | Healthcheck over TCP, init folder mounted read-only |
| `redis` | Job queue, cache | Exact version |
| `seaweedfs` | Files, speaking the S3 language | Local replacement for cloud storage |
| `api` | Dashboard API and chat | Waits for healthy services |
| `worker` | Slow jobs | Same image as api, other command |
| `frontend` | Dashboard | Hot reload in the override file |

**The first start of the database.** [01-roles.sh](../../../kothok/docker/db/init/01-roles.sh) runs once, only when the volume is empty. It:

1. turns on the extensions `vector` and `pg_trgm`,
2. makes the role `app`, which **cannot** skip row security (`NOBYPASSRLS`).

If you edit this file later, nothing happens on your laptop, because your volume is not empty. This surprises everyone once.

**Ports are tied to 127.0.0.1.** Without that, anyone on your Wi-Fi could open your database.

## The Makefile: short names

| Command | Does |
|---|---|
| `make up` | Start everything and wait until healthy |
| `make ps`, `make logs` | Look at it |
| `make migrate` | Update the tables |
| `make seed` | Add demo data |
| `make test`, `make lint` | Check the code |
| `make down` | Stop, keep data |
| `make down-volumes` | Stop and **delete all local data** |

## Story: "my file stays pending forever"

Uploads worked, but the status stayed `pending`. No error anywhere. The cause: the `worker` service was missing from Compose. The API put jobs on the board, but there was no kitchen (fix in PR 87).

It also happened while building mini-kothok: the very first source was made before the worker existed, and stayed `pending`.

**How to think:** follow the job. Was it created? Is it in the queue? Is someone taking it?

## In production

The same base file runs on the server. A production file adds Caddy, memory limits and no open database port ([lesson 43](../part-9-ship/43-deployment.md)). LiveKit and `voice-agent` join for voice.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-09 -->

## Practice

- 🟢 In the real `kothok` folder, run only `docker compose ps`. Match each line to the picture.
- 🟡 In mini-kothok, break it like the story: `docker compose stop worker`, add a source, watch it stay `pending`. Then `docker compose start worker`. What happens to the waiting source, and why?
- 🔴 Find the row in the queue while the worker is stopped: `docker compose exec redis redis-cli zrange arq:queue 0 -1`. Then find out what is inside `arq:job:<id>` (`type` and `ttl`).

<details><summary>Answer for 🟡</summary>

It becomes `done`. The job waited in Redis. A queue separates "asked for" from "done", so a worker that stops for a while loses nothing.
</details>

## Check yourself

<details><summary>Why do api and worker use the same image?</summary>

So they always have the same code. The tests in the worker then test exactly the engine that customers use in api.
</details>

## Summary

Kothok's Docker is six services with exact versions, health checks and private ports. When something hangs, follow the data from box to box until you find the box that is missing or not healthy.

**Go deeper, from zero:** [Guide 18: Docker, zero to deep](../../guides/g18-docker.md) · [Guide 19: Build your first backend in four steps](../../guides/g19-first-app.md)

---

← [08 Docker Compose](../part-2-docker/08-compose.md) · [Syllabus](../../SYLLABUS.md) · [10 Async: waiting without blocking](../part-3-backend/10-async.md) →
