# Guide 17: The rest of the toolbox, and the map of everything

**For:** everybody · **Practice:** find each tool in the project

## What

The smaller tools of Kothok, each in a few lines, basic to deep. And at the end a **map**: every concept in the project, and where you can learn it.

## Why

A project has many names that nobody explains: uv, ruff, ONNX, structlog. You do not need to master all of them. You must know what each is **for**, and where to look when it breaks.

## Picture

```
 write code ─► ruff, prettier (style) ─► mypy, tsc (types) ─► tests ─► image ─► Caddy ─► visitor
               uv, pnpm (install)                                       │
                                          structlog, Langfuse (see what happens inside)
```

## Tools for developers

**uv** installs Python packages, very quickly. `pyproject.toml` says what we want, `uv.lock` says exactly which version. `uv sync --frozen` installs only what the lock file says. *Deep:* the Dockerfile copies these two files **before** the code, so that Docker can keep the installed layer ([lesson 07](../lessons/part-2-docker/07-docker-basics.md)).

**pnpm** does the same for the frontend. It keeps every package once on your disk and links it into projects. *Deep:* a package can only use what it has written in its own list. So hidden dependencies are found early.

**ruff** finds mistakes and formats Python. Kothok switches on `ASYNC` rules: ruff warns when you use `time.sleep` inside `async def`. That is the mistake from [guide 4](g04-fastapi-speed.md), found without running anything. `# noqa: B008` means: "I know this rule, here it does not fit".

**mypy** checks type hints, `strict` in Kothok. **tsc** does it for TypeScript. **ESLint** and **Prettier** are the ruff of the frontend.

**make** gives long commands short names. `make help` lists them ([Makefile](../../kothok/Makefile)).

**GitHub Actions** runs all of this for each pull request ([lesson 40](../lessons/part-9-ship/40-tests-ci.md)).

## Libraries in the backend

**httpx** asks other servers, with `await`. *Basic:* `await client.get(url, timeout=5)`. *Medium:* one client for many requests keeps connections open. *Deep:* always set a timeout, and never follow a visitor's address without the SSRF guard ([lesson 18](../lessons/part-4-knowledge/18-crawler.md)).

**structlog** writes logs as data, not as sentences: `log.info("http_request", status_code=200, duration_ms=4.5)`. *Deep:* `contextvars` add the request id to every line by themselves, although many requests run at the same time. Never write passwords, cookies or a customer's text into a log.

**Authlib** does the Google login ([lesson 14](../lessons/part-3-backend/14-auth.md)). Write your own login only for learning.

**aioboto3 and S3.** S3 is a language for file storage: a *bucket* and a *key*, like a shelf and a label. SeaweedFS speaks it on our server. *Medium:* a **presigned URL** is a link that works for a few minutes, so the browser gets the file without passing our API. *Deep:* a file and its database row are two systems, without a common transaction. So Kothok removes the file again if the row cannot be saved ([lesson 15](../lessons/part-4-knowledge/15-uploads-storage.md)).

**pypdf, python-docx, trafilatura** turn PDF, Word and web pages into text ([lesson 17](../lessons/part-4-knowledge/17-parsing-bangla.md)).

**ONNX Runtime** runs a trained model without the big training library. It is small, and quick on a normal processor. Kothok plans it for embeddings ([guide 10](g10-embeddings-pgvector.md)).

## Services

**Langfuse** shows each answer as a timeline: search 12 ms, model 430 ms. *Deep:* Kothok sends this **after** the answer in the background. If Langfuse is away, no customer notices.

**LiveKit** carries live sound with WebRTC. *Basic:* a *room* where customer and agent meet. *Medium:* the browser gets a short-lived *token* from our API, never the secret. *Deep:* UDP loses a packet instead of waiting for it, because late sound is worse than missing sound ([lesson 36](../lessons/part-8-customers/36-voice-pipeline.md)).

**Caddy** stands in front and speaks HTTPS. It gets and renews the certificates by itself ([lesson 43](../lessons/part-9-ship/43-deployment.md)).

**Preact and Shadow DOM** make the chat box small, and protect it from the styles of the shop's page ([lesson 34](../lessons/part-8-customers/34-widget.md)).

## The map: every concept, and where to learn it

| Concept | Basic | Deep |
|---|---|---|
| Request, response, status | [Lesson 02](../lessons/part-0-big-picture/02-how-programs-talk.md) | [Guide 2](g02-fastapi-zero.md) |
| Async, event loop, threads | [Lesson 10](../lessons/part-3-backend/10-async.md) | [Guide 4](g04-fastapi-speed.md) |
| Dependencies, middleware, errors | [Lesson 11](../lessons/part-3-backend/11-request-path.md) | [Guide 3](g03-fastapi-in-kothok.md) |
| Checking data | [Lesson 11](../lessons/part-3-backend/11-request-path.md) | [Guide 5](g05-pydantic.md) |
| SQL, indexes, transactions | [Lesson 12](../lessons/part-3-backend/12-database-migrations.md) | [Guide 6](g06-postgresql.md) |
| ORM, sessions, pool, migrations | [Lesson 12](../lessons/part-3-backend/12-database-migrations.md) | [Guide 7](g07-sqlalchemy.md) |
| Tenants and RLS | [Lesson 13](../lessons/part-3-backend/13-tenant-isolation.md) | [Guide 7](g07-sqlalchemy.md) |
| Sessions, OAuth, CSRF | [Lesson 14](../lessons/part-3-backend/14-auth.md) | [Lesson 41](../lessons/part-9-ship/41-security.md) |
| Queue, retry, cache | [Lesson 16](../lessons/part-4-knowledge/16-background-jobs.md) | [Guide 8](g08-redis-arq.md) |
| RAG, chunks, grounding | [Guide 9](g09-rag-zero.md) | [Lesson 23](../lessons/part-5-answers/23-grounded-answers.md) |
| Embeddings, vectors, HNSW | [Lesson 22](../lessons/part-5-answers/22-hybrid-search.md) | [Guide 10](g10-embeddings-pgvector.md) |
| Trigrams, RRF, reranker | [Lesson 22](../lessons/part-5-answers/22-hybrid-search.md) | [Guide 11](g11-hybrid-search.md) |
| Prompts, tokens, injection | [Lesson 23](../lessons/part-5-answers/23-grounded-answers.md) | [Guide 12](g12-language-models.md) |
| Recall, MRR, limits | [Lesson 29](../lessons/part-7-verification/29-benchmark.md) | [Guide 13](g13-rag-quality.md) |
| Scenarios, grading, score | [Lesson 30](../lessons/part-7-verification/30-test-callers.md) | [Lesson 32](../lessons/part-7-verification/32-readiness-score.md) |
| Latency, p95, parallel work | [Lesson 26](../lessons/part-6-latency/26-measuring.md) | [Deep dive 1](../deep-dives/d1-how-fast-is-the-api.md) |
| Load and limits | [Lesson 44](../lessons/part-9-ship/44-operations.md) | [Deep dive 2](../deep-dives/d2-many-people-at-once.md) |
| React, state, effects | [Lesson 33](../lessons/part-8-customers/33-dashboard.md) | [Guide 14](g14-typescript-react.md) |
| Next.js, languages, hydration | [Lesson 33](../lessons/part-8-customers/33-dashboard.md) | [Guide 15](g15-nextjs.md) |
| Page loading, bundles | [Lesson 35](../lessons/part-8-customers/35-bundle-size.md) | [Deep dive 4](../deep-dives/d4-how-bundling-works.md) |
| Voice, WebRTC, turns | [Lesson 36](../lessons/part-8-customers/36-voice-pipeline.md) | [Lesson 37](../lessons/part-8-customers/37-voice-turns.md), [Guide 20](g20-voice.md) |
| Tests and CI | [Lesson 40](../lessons/part-9-ship/40-tests-ci.md) | [Guide 16](g16-testing.md) |
| Docker and Compose | [Lesson 07](../lessons/part-2-docker/07-docker-basics.md) | [Guide 18](g18-docker.md) |
| API, database, cache and worker together | [Guide 19](g19-first-app.md) | [Lesson 42](../lessons/part-9-ship/42-system-design.md) |
| Design documents, ADRs | [Lesson 04](../lessons/part-1-planning/04-from-idea-to-issue.md) | [Deep dive 5](../deep-dives/d5-how-we-keep-the-design-documents.md) |
| System design, all connections | [Lesson 42](../lessons/part-9-ship/42-system-design.md) | [Deep dive 6](../deep-dives/d6-every-connection.md) |

The reason for every single package is in [every dependency and why](../reference/dependencies.md).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g17 -->

## Practice

- 🟢 Run `make help` in `kothok/` and explain each command in one sentence.
- 🟡 Find one line with `# noqa` in the backend. Which rule is switched off, and is the reason good?
- 🔴 Choose one package and remove it in your thoughts. Which files break? What would you write yourself, and how long would it take?

## Check yourself

<details><summary>Why do we commit the lock file?</summary>

So that every laptop, CI and the server install exactly the same versions. Otherwise "it works on my machine" comes back.
</details>
<details><summary>Langfuse is not reachable. What does the customer notice?</summary>

Nothing. Times are sent in the background after the answer.
</details>

## Summary

Each tool has one job. Know the job, know where it is used, and learn it deeply when you need it. The map shows you the way.
