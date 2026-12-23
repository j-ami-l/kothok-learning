# Guide 0: The beginner's road

**For:** you are new to FastAPI, databases, Redis or Docker · **Start here**

## What

One road through the whole course. It mixes the **lessons** (how Kothok works) with the **tool guides** (how FastAPI, PostgreSQL, Redis and Docker work), so every tool comes shortly before you need it.

## Why

The lessons follow the product, and the guides follow the tools. If you read all lessons first, you meet a tool before you know it. If you read all guides first, you learn tools without knowing what for. The road goes back and forth in the right order.

## Picture

<!-- viz:g00-road -->

## How to walk

- Go from top to bottom. Do not jump over stage 2: everything later stands on it.
- Each guide has three levels. **Read levels 1 and 2 now.** Come back for level 3 when you have finished the road once. It is fine if level 3 feels hard.
- A page is finished when you can **explain it aloud** in easy words, not when you have read it.
- A dotted word shows its meaning when you press it.
- Stuck for more than 20 minutes? Write down what you expected and what you saw, look into [when things break](../reference/troubleshooting.md), and go on. Many things become clear one page later.

## Before you start: the terminal

The *terminal* is a window where you type commands instead of clicking. You need only these:

| You type | It does |
|---|---|
| `pwd` | Shows the folder you are in |
| `ls` | Shows the files here |
| `cd first-app` | Goes into a folder (`cd ..` goes back out) |
| `cat main.py` | Shows a file |
| `Ctrl+C` | Stops the running program |
| Arrow up | Brings back your last command |

Three things that beginners meet on the first day:

- A command works in **one folder**. "No such file" nearly always means: you are in another folder. Type `pwd`.
- No answer is often good news. Many commands speak only when something is wrong.
- Read an error **from the bottom**. The last line usually names the problem.

Docker makes the laptop work. Start only what you need now, and stop it afterwards with `docker compose down` (your data stays).

## Words that you meet at once

| Word | In easy words |
|---|---|
| Server | A program that waits for questions and answers them. Also the computer it runs on |
| Client | The one who asks: a browser, a phone, another program |
| Library, package | Code that somebody else wrote and you use |
| Framework | A big library that gives your program its shape. You fill in the parts |
| Port | A door number of a computer |
| Environment variable | A setting given to a program from outside, for example a password |
| Log | The diary of a program |
| Repository | A project folder whose history Git remembers |

## The road

### Stage 1: See the whole thing

| Read | How |
|---|---|
| [Lesson 01: What is Kothok?](../lessons/part-0-big-picture/01-what-is-kothok.md) | read and practise |
| [Lesson 02: How programs talk](../lessons/part-0-big-picture/02-how-programs-talk.md) | the two `curl` commands can wait |
| [Lesson 03: A tour of the finished Kothok](../lessons/part-0-big-picture/03-tour-of-finished-kothok.md) | only look at the map, you will come back |

**After this you can** say what Kothok does, and what an API, a database and a worker are.

### Stage 2: The four basic tools

| Read | How |
|---|---|
| [Guide 18: Docker, zero to deep](g18-docker.md) | levels 1 and 2 |
| [Lesson 07: Docker basics](../lessons/part-2-docker/07-docker-basics.md) | read and practise |
| [Lesson 08: Docker Compose](../lessons/part-2-docker/08-compose.md) | read and practise |
| [Guide 1: The Python you need for Kothok](g01-python.md) | level 1, then level 2 slowly |
| [Guide 2: FastAPI from zero](g02-fastapi-zero.md) | levels 1 and 2, lab `fastapi` can wait |
| [Guide 6: PostgreSQL and SQL, zero to deep](g06-postgresql.md) | level 1, and transactions in level 2 |
| [Guide 8: Redis and arq, zero to deep](g08-redis-arq.md) | level 1 |
| [Guide 19: Build your first backend in four steps](g19-first-app.md) | **build it**, all four steps |

**After this you can** start a program with Docker, write an API, and say why a database, a cache and a worker are needed.

### Stage 3: How a team works

| Read | How |
|---|---|
| [Lesson 04: From idea to issue](../lessons/part-1-planning/04-from-idea-to-issue.md) | read and practise |
| [Lesson 05: The issue sequence, F0 to v1.1](../lessons/part-1-planning/05-issue-sequence.md) | lab `issues` |
| [Lesson 06: Git, step by step](../lessons/part-1-planning/06-git.md) | with the Git playground |

**After this you can** turn an idea into an issue, a branch and a commit.

### Stage 4: A real backend

| Read | How |
|---|---|
| [Lesson 09: Kothok's Docker, line by line](../lessons/part-2-docker/09-kothok-docker-tour.md) | read and practise |
| [Lesson 10: Async: waiting without blocking](../lessons/part-3-backend/10-async.md) | lab `async` |
| [Guide 4: Why FastAPI is fast, and when it is not](g04-fastapi-speed.md) | levels 1 and 2 |
| [Lesson 11: The path of one request](../lessons/part-3-backend/11-request-path.md) | read and practise |
| [Guide 5: Pydantic, the guard for data](g05-pydantic.md) | read and practise |
| [Guide 3: FastAPI the way Kothok uses it](g03-fastapi-in-kothok.md) | now do lab `fastapi` |
| [Lesson 12: Database and migrations](../lessons/part-3-backend/12-database-migrations.md) | lab `database` |
| [Guide 7: SQLAlchemy, asyncpg and Alembic](g07-sqlalchemy.md) | read and practise |
| [Lesson 13: Tenant isolation with RLS](../lessons/part-3-backend/13-tenant-isolation.md) | the most important lesson of this part |
| [Lesson 14: Sign-in, sessions, CSRF, roles](../lessons/part-3-backend/14-auth.md) | lab `auth` |

**After this you can** follow one request from the browser to the table, and explain why one shop never sees another.

### Stage 5: Knowledge goes in

| Read | How |
|---|---|
| [Lesson 15: Uploads and file storage](../lessons/part-4-knowledge/15-uploads-storage.md) | lab `uploads` |
| [Lesson 16: Background jobs](../lessons/part-4-knowledge/16-background-jobs.md) | lab `jobs` |
| [Guide 8: Redis and arq, zero to deep](g08-redis-arq.md) | levels 2 and 3 |
| [Lesson 17: Parsing and Bangla text](../lessons/part-4-knowledge/17-parsing-bangla.md) | lab `bangla` |
| [Lesson 18: The crawler and the SSRF guard](../lessons/part-4-knowledge/18-crawler.md) | lab `crawler` |
| [Guide 9: RAG from zero](g09-rag-zero.md) | read and practise |
| [Lesson 19: Chunking](../lessons/part-4-knowledge/19-chunking.md) | lab `chunking` |
| [Lesson 20: Facts: extract, missing, conflicting](../lessons/part-4-knowledge/20-facts.md) | lab `facts` |
| [Lesson 21: Approval and knowledge releases](../lessons/part-4-knowledge/21-approval-releases.md) | lab `releases` |

**After this you can** explain how a website becomes small, approved pieces of knowledge.

### Stage 6: Answers come out

| Read | How |
|---|---|
| [Guide 10: Embeddings and pgvector](g10-embeddings-pgvector.md) | read and practise |
| [Lesson 22: Hybrid search](../lessons/part-5-answers/22-hybrid-search.md) | lab `search` |
| [Guide 11: Search that finds: trigrams, hybrid and reranker](g11-hybrid-search.md) | read and practise |
| [Guide 12: Language models and prompts](g12-language-models.md) | read and practise |
| [Lesson 23: Grounded answers and "not sure"](../lessons/part-5-answers/23-grounded-answers.md) | lab `prompt` |
| [Lesson 24: Streaming chat](../lessons/part-5-answers/24-streaming-chat.md) | read and practise |
| [Lesson 25: Agent builder, packs and versions](../lessons/part-5-answers/25-agent-builder.md) | read and practise |

**After this you can** explain RAG, and why the agent says "not sure".

### Stage 7: Make it quick

| Read | How |
|---|---|
| [Lesson 26: Measure first: p50, p95, budgets](../lessons/part-6-latency/26-measuring.md) | lab `latency` |
| [Lesson 27: Parallel work](../lessons/part-6-latency/27-parallel.md) | read and practise |
| [Lesson 28: Cache, fact lookup, reranker](../lessons/part-6-latency/28-cache-facts-rerank.md) | lab `cache` |
| [Deep dive 1: How fast is the API?](../deep-dives/d1-how-fast-is-the-api.md) | read and practise |
| [Deep dive 2: Many people at once (load)](../deep-dives/d2-many-people-at-once.md) | read and practise |

**After this you can** measure before you change, and say where the time goes.

### Stage 8: Prove that it is right

| Read | How |
|---|---|
| [Guide 16: Tests from zero: pytest and Vitest](g16-testing.md) | levels 1 and 2 |
| [Lesson 29: The Bangla benchmark: choosing models](../lessons/part-7-verification/29-benchmark.md) | lab `benchmark` |
| [Guide 13: Is your RAG good? Measure it](g13-rag-quality.md) | lab `rag` |
| [Lesson 30: Scenarios and simulated callers](../lessons/part-7-verification/30-test-callers.md) | read and practise |
| [Lesson 31: Grading the answers](../lessons/part-7-verification/31-grading.md) | lab `grading` |
| [Lesson 32: Readiness Score, gates, report](../lessons/part-7-verification/32-readiness-score.md) | lab `readiness` |

**After this you can** explain the Readiness Score and what stops a bad agent.

### Stage 9: Reach the customers

| Read | How |
|---|---|
| [Guide 14: TypeScript and React from zero](g14-typescript-react.md) | read and practise |
| [Guide 15: Next.js, two languages and Tailwind](g15-nextjs.md) | read and practise |
| [Lesson 33: The dashboard: Next.js, bn/en, typed client](../lessons/part-8-customers/33-dashboard.md) | lab `i18n` |
| [Deep dive 3: How a web page loads](../deep-dives/d3-how-a-page-loads.md) | read and practise |
| [Lesson 34: The chat widget](../lessons/part-8-customers/34-widget.md) | read and practise |
| [Lesson 35: Bundle size and Shadow DOM](../lessons/part-8-customers/35-bundle-size.md) | lab `bundle` |
| [Deep dive 4: How bundling works](../deep-dives/d4-how-bundling-works.md) | read and practise |
| [Lesson 36: Voice: from sound to answer to sound](../lessons/part-8-customers/36-voice-pipeline.md) | lab `voice` |
| [Lesson 37: Voice turns, interruptions, tokens](../lessons/part-8-customers/37-voice-turns.md) | read and practise |
| [Guide 20: Voice, from sound to a phone-like talk](g20-voice.md) | read and practise |
| [Lesson 38: Conversations and human handoff](../lessons/part-8-customers/38-conversations-handoff.md) | lab `handoff` |
| [Lesson 39: Change monitoring and retesting](../lessons/part-8-customers/39-change-monitoring.md) | lab `changes` |

**After this you can** explain what happens between a click and a drawn page.

### Stage 10: Ship it, and think big

| Read | How |
|---|---|
| [Lesson 40: Tests and CI](../lessons/part-9-ship/40-tests-ci.md) | read and practise |
| [Lesson 41: Security as one picture](../lessons/part-9-ship/41-security.md) | read and practise |
| [Lesson 42: System design, all together](../lessons/part-9-ship/42-system-design.md) | read and practise |
| [Lesson 43: Deployment: VPS, HTTPS, Vercel](../lessons/part-9-ship/43-deployment.md) | read and practise |
| [Lesson 44: Operations: backup, load test, incidents](../lessons/part-9-ship/44-operations.md) | read and practise |
| [Deep dive 5: How we keep the design documents](../deep-dives/d5-how-we-keep-the-design-documents.md) | read and practise |
| [Deep dive 6: Every connection in Kothok](../deep-dives/d6-every-connection.md) | read and practise |
| [Guide 17: The rest of the toolbox, and the map of everything](g17-toolbox.md) | the map of every idea |
| [Lesson 45: Final project](../lessons/part-9-ship/45-final-project.md) | your own feature |

**After this you can** build, defend and run a feature of your own.

## Where each tool is taught

| I want to understand | First | Then | Deep |
|---|---|---|---|
| Docker | [Guide 18: Docker, zero to deep](g18-docker.md) | [Lesson 09: Kothok's Docker, line by line](../lessons/part-2-docker/09-kothok-docker-tour.md) | Level 3 of guide 18 |
| FastAPI | [Guide 2: FastAPI from zero](g02-fastapi-zero.md) | [Guide 3: FastAPI the way Kothok uses it](g03-fastapi-in-kothok.md) | [Guide 4: Why FastAPI is fast, and when it is not](g04-fastapi-speed.md) |
| Database | [Guide 6: PostgreSQL and SQL, zero to deep](g06-postgresql.md) | [Lesson 12: Database and migrations](../lessons/part-3-backend/12-database-migrations.md) | [Lesson 13: Tenant isolation with RLS](../lessons/part-3-backend/13-tenant-isolation.md) |
| Redis | [Guide 8: Redis and arq, zero to deep](g08-redis-arq.md) | [Lesson 16: Background jobs](../lessons/part-4-knowledge/16-background-jobs.md) | [Lesson 28: Cache, fact lookup, reranker](../lessons/part-6-latency/28-cache-facts-rerank.md) |
| All four together | [Guide 19: Build your first backend in four steps](g19-first-app.md) | [Lesson 11: The path of one request](../lessons/part-3-backend/11-request-path.md) | [Deep dive 6: Every connection in Kothok](../deep-dives/d6-every-connection.md) |

## Check yourself

<details><summary>Do I have to finish a guide before I go on?</summary>

No. Levels 1 and 2 are enough for the first time. Level 3 answers questions that you will only have later.
</details>
<details><summary>I already know Docker. May I skip it?</summary>

Skip the guide, but do lesson 08 and guide 19. If its four steps feel easy, you are right.
</details>

## Summary

First see the whole, then learn four tools and build something small with them, and then walk through Kothok with open eyes. Levels 1 and 2 now, level 3 later.
