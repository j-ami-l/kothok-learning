# mini-kothok: Kothok's ideas, small enough to read in one day

A working copy of the ideas in Kothok. It has real Docker, PostgreSQL with RLS, Redis, a worker, streaming chat, releases, test runs and a widget.

```
 Browser / widget ──► api ──► PostgreSQL (data, vectors, RLS)
                       │  └──► Redis (cache, job queue, rate limits)
                       └─job─► worker (chunks, facts, test runs) ──► PostgreSQL
```

## What is a toy here

| Part | mini-kothok | Real Kothok |
|---|---|---|
| Embedding | Counts 3-letter pieces: sees letters, not meaning | A trained multilingual model |
| LLM | Repeats the best lines after a 400 ms wait | A hosted model behind the `LLM` interface |
| Facts | Finds `name: value` lines | A model extracts them, code checks them |
| Login | You only pick a workspace | Google OAuth, sessions, roles |
| Voice | Not here. Use the `voice` lab | LiveKit, STT, TTS |

Everything around those toys (isolation, queue, search SQL, cache keys, releases, gates) uses the same ideas as the real design.

## Run it

All commands start in this folder.

```bash
cp -n .env.example .env
```

```bash
docker compose up -d --build --wait api worker demo-site
```

Open <http://localhost:8100>. Pick `red-shop`, add a source, press Approve, wait for the test run, then make the version live and ask a question.

Ports: **8100** app, **8101** demo customer website, **55432** database. They do not clash with Kothok's ports.

| I want to | Command |
|---|---|
| Ask from the terminal | `docker compose exec api python ask.py red-shop "delivery inside dhaka?"` |
| Measure latency | `docker compose exec api python bench.py` |
| Run the tests | `docker compose exec api python -m unittest discover -s tests` |
| See logs | `docker compose logs -f api worker` |
| Repair hanging jobs (after Redis stopped) | `docker compose restart worker` |
| Look in the database | `docker compose exec db psql -U admin mini` |
| Stop, keep the data | `docker compose down` |
| Stop and **delete the data** | `docker compose down -v` |

`bench.py` needs one live version in `red-shop` that answers `ঢাকার ভিতরে ডেলিভারি চার্জ কত?` from text. Lesson 26 shows how.

## The 9 steps

Each step is a Git tag. To see exactly what a step added:

```bash
git diff mini-step-3 mini-step-4 -- .
```

| Step | What was added | Lessons | Main files |
|---|---|---|---|
| 1 | One container that answers `/health` | 07 | `Dockerfile`, `compose.yml` |
| 2 | PostgreSQL, migrations, RLS, login cookie | 08, 11, 12, 13 | `db/init`, `migrate.py`, `app/db.py`, `app/security.py` |
| 3 | Redis queue and a worker | 16 | `app/worker.py`, `app/text.py` |
| 4 | Hybrid search, "not sure", streaming chat | 22, 23, 24 | `app/search.sql`, `app/answers.py` |
| 5 | Parallel cache and a benchmark | 26, 27, 28 | `app/cache.py`, `bench.py` |
| 6 | Facts, conflicts, approval, releases, versions | 20, 21, 25 | `app/knowledge.py` |
| 7 | Scenarios, grading, score, gates | 30, 31, 32 | `app/testing.py`, `app/packs.py` |
| 8 | Widget, conversations, handoff, inbox | 34, 38 | `app/static/widget.js`, `app/chat.py` |
| 9 | Change detection and retest | 39 | `PUT /sources/{id}` in `app/main.py` |

## Try the widget

1. Log in on <http://localhost:8100> as a workspace that has a live version.
2. Make a key. In the same page, open the browser console (F12) and run:

```js
await (await fetch("/widget", {method: "POST", headers: {"content-type": "application/json"}, body: '{"allowed_origin": "http://localhost:8101"}'})).json()
```

3. Open `http://localhost:8101/?key=` and paste the key at the end.
