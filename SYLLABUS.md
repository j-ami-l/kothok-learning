# Syllabus: the complete Kothok

**Written:** 2026-12-23. This guide teaches Kothok as the **finished product**: all features F0 to F12, voice, and deployment.

## 1. How this order was chosen

First the real project was read: code, 26 decision records, requirements, GitHub issues and history. Then one question set the order:

> **What must you already know before this part makes sense?**

```
 Part 0  Big picture          "What are we building?"
    │
 Part 1  Planning and Git     "How does an idea become an issue, then code?"
    │
 Part 2  Docker               "How does it all start with one command?"
    │
 Part 3  Backend              "How does one request travel safely?"
    │
 Part 4  Knowledge in         "How does a website become approved knowledge?"
    │
 Part 5  Answers out          "How does a question become a true answer?"
    │
 Part 6  Latency              "How do we make it fast, and prove it?"
    │
 Part 7  Verification         "How do we prove the agent is right?"
    │
 Part 8  Reaching customers   "How do real people use it, and how does it stay right?"
    │
 Part 9  Ship it              "How does the whole system stay safe and alive?"
```

- It follows **one piece of data**: a website goes in (Part 4), an answer comes out (Part 5), it is proved right (Part 7), a customer hears it (Part 8).
- Speed comes **after** correctness. The task list does the same: F4-4 (measure) comes before F4-5 (make faster).
- System design comes **near the end**, when you have already touched every box in the diagram.

## 2. The two labels

| Label | Meaning |
|---|---|
| 🧱 | The code is in `../kothok` today. The lesson links to it |
| 📐 | Taught from the design: SRS, architecture and ADRs. The final file names may differ |

Both are taught fully. The label only tells you whether to look for a file.

## 3. Every lesson has the same shape

```
 What ──► Why ──► Picture ──► Step by step ──► In Kothok ──► Practice ──► Check yourself ──► Summary
```

Practice levels: 🟢 basic (follow it) · 🟡 medium (change it) · 🔴 deep (design, break or measure it).

## 4. The lessons

| # | Lesson | Feature | Label | Practice |
|---|---|---|---|---|
| | **Part 0: Big picture** | | | |
| 01 | [What is Kothok?](lessons/part-0-big-picture/01-what-is-kothok.md) | all | 📐 | on paper |
| 02 | [How programs talk](lessons/part-0-big-picture/02-how-programs-talk.md) | F0 | 🧱 | terminal |
| 03 | [A tour of the finished Kothok](lessons/part-0-big-picture/03-tour-of-finished-kothok.md) | all | 📐 | on paper |
| | **Part 1: Planning and Git** | | | |
| 04 | [From idea to issue](lessons/part-1-planning/04-from-idea-to-issue.md) | process | 🧱 | on paper |
| 05 | [The issue sequence, F0 to v1.1](lessons/part-1-planning/05-issue-sequence.md) | process | 🧱 | `issues` |
| 06 | [Git, step by step](lessons/part-1-planning/06-git.md) | F0-1 | 🧱 | git playground |
| | **Part 2: Docker** | | | |
| 07 | [Docker basics](lessons/part-2-docker/07-docker-basics.md) | F0-2 | 🧱 | mini step 1 |
| 08 | [Docker Compose](lessons/part-2-docker/08-compose.md) | F0-2 | 🧱 | mini step 2 |
| 09 | [Kothok's Docker, line by line](lessons/part-2-docker/09-kothok-docker-tour.md) | F0-2 | 🧱 | break it |
| | **Part 3: Backend** | | | |
| 10 | [Async: waiting without blocking](lessons/part-3-backend/10-async.md) | F0-9 | 🧱 | `async` |
| 11 | [The path of one request](lessons/part-3-backend/11-request-path.md) | F0-4 | 🧱 | mini step 2 |
| 12 | [Database and migrations](lessons/part-3-backend/12-database-migrations.md) | F0-3 | 🧱 | mini step 2 |
| 13 | [Tenant isolation with RLS](lessons/part-3-backend/13-tenant-isolation.md) | F0-5 | 🧱 | mini step 2 |
| 14 | [Sign-in, sessions, CSRF, roles](lessons/part-3-backend/14-auth.md) | F1 | 🧱 | `auth` |
| | **Part 4: Knowledge in** | | | |
| 15 | [Uploads and file storage](lessons/part-4-knowledge/15-uploads-storage.md) | F2-3 | 🧱 | `uploads` |
| 16 | [Background jobs](lessons/part-4-knowledge/16-background-jobs.md) | F2-3 | 🧱 | `jobs`, mini step 3 |
| 17 | [Parsing and Bangla text](lessons/part-4-knowledge/17-parsing-bangla.md) | F2-3 | 🧱 | `bangla` |
| 18 | [The crawler and the SSRF guard](lessons/part-4-knowledge/18-crawler.md) | F2-4 | 📐 | `crawler` |
| 19 | [Chunking](lessons/part-4-knowledge/19-chunking.md) | F2-5 | 🧱 | `chunking` |
| 20 | [Facts: extract, missing, conflicting](lessons/part-4-knowledge/20-facts.md) | F3-2, F3-3 | 📐 | `facts`, mini step 6 |
| 21 | [Approval and knowledge releases](lessons/part-4-knowledge/21-approval-releases.md) | F3-4 to F3-6 | 📐 | `releases`, mini step 6 |
| | **Part 5: Answers out** | | | |
| 22 | [Hybrid search](lessons/part-5-answers/22-hybrid-search.md) | F4-1, F4-2 | 🧱 | `search`, mini step 4 |
| 23 | [Grounded answers and "not sure"](lessons/part-5-answers/23-grounded-answers.md) | F4-3, F11-4 | 🧱 | `prompt` |
| 24 | [Streaming chat](lessons/part-5-answers/24-streaming-chat.md) | F0-10, F4-7 | 🧱 | mini step 4 |
| 25 | [Agent builder, packs and versions](lessons/part-5-answers/25-agent-builder.md) | F5 | 🧱 | mini step 6 |
| | **Part 6: Latency** | | | |
| 26 | [Measure first: p50, p95, budgets](lessons/part-6-latency/26-measuring.md) | F4-4 | 🧱 | `latency` |
| 27 | [Parallel work](lessons/part-6-latency/27-parallel.md) | F4-5 | 🧱 | `async` 🔴 |
| 28 | [Cache, fact lookup, reranker](lessons/part-6-latency/28-cache-facts-rerank.md) | F4-5, F4-6 | 🧱 | `cache`, mini step 5 |
| | **Part 7: Verification** | | | |
| 29 | [The Bangla benchmark: choosing models](lessons/part-7-verification/29-benchmark.md) | F11 | 🧱 | `benchmark` |
| 30 | [Scenarios and simulated callers](lessons/part-7-verification/30-test-callers.md) | F6 | 📐 | mini step 7 |
| 31 | [Grading the answers](lessons/part-7-verification/31-grading.md) | F7-1, F7-2 | 📐 | `grading` |
| 32 | [Readiness Score, gates, report](lessons/part-7-verification/32-readiness-score.md) | F7-3 to F7-5 | 📐 | `readiness`, mini step 7 |
| | **Part 8: Reaching customers** | | | |
| 33 | [The dashboard: Next.js, bn/en, typed client](lessons/part-8-customers/33-dashboard.md) | F0-6, F0-8 | 🧱 | `i18n` |
| 34 | [The chat widget](lessons/part-8-customers/34-widget.md) | F8-1, F8-2 | 📐 | mini step 8 |
| 35 | [Bundle size and Shadow DOM](lessons/part-8-customers/35-bundle-size.md) | F8-3 | 📐 | `bundle` |
| 36 | [Voice: from sound to answer to sound](lessons/part-8-customers/36-voice-pipeline.md) | F9-1 | 📐 | `voice` |
| 37 | [Voice turns, interruptions, tokens](lessons/part-8-customers/37-voice-turns.md) | F9-1, F9-2 | 📐 | `voice` 🔴 |
| 38 | [Conversations and human handoff](lessons/part-8-customers/38-conversations-handoff.md) | F10 | 📐 | `handoff`, mini step 8 |
| 39 | [Change monitoring and retesting](lessons/part-8-customers/39-change-monitoring.md) | F12 | 📐 | `changes`, mini step 9 |
| | **Part 9: Ship it** | | | |
| 40 | [Tests and CI](lessons/part-9-ship/40-tests-ci.md) | F0-3 | 🧱 | mini tests |
| 41 | [Security as one picture](lessons/part-9-ship/41-security.md) | all | 📐 | attack mini-kothok |
| 42 | [System design, all together](lessons/part-9-ship/42-system-design.md) | all | 📐 | on paper |
| 43 | [Deployment: VPS, HTTPS, Vercel](lessons/part-9-ship/43-deployment.md) | REL-1 | 📐 | production Compose |
| 44 | [Operations: backup, load test, incidents](lessons/part-9-ship/44-operations.md) | REL-2 to REL-4 | 📐 | backup drill |
| 45 | [Final project](lessons/part-9-ship/45-final-project.md) | all | — | build a feature |

### New here? Take the beginner's road

[Guide 0: The beginner's road](guides/g00-road.md) puts lessons, guides and deep dives into **one** reading order. The tools (Docker, FastAPI, PostgreSQL, Redis) come first, and you build a small app with them in [guide 19](guides/g19-first-app.md). Then you walk through Kothok.

### Tool guides: zero to deep

Each guide starts at zero with one tool or idea, and ends with how Kothok uses it. Guide 0 tells you when to read which one. Guide 17 has a map of every concept.

| Guide | Topic | Read it |
|---|---|---|
| 0 | [The beginner's road](guides/g00-road.md) | **First** |
| 1 | [The Python you need for Kothok](guides/g01-python.md) | Before Part 3 |
| 2 | [FastAPI from zero](guides/g02-fastapi-zero.md) | Lesson 11 |
| 3 | [FastAPI the way Kothok uses it](guides/g03-fastapi-in-kothok.md) | Lesson 14 |
| 4 | [Why FastAPI is fast, and when it is not](guides/g04-fastapi-speed.md) | Lesson 11 |
| 5 | [Pydantic, the guard for data](guides/g05-pydantic.md) | Lesson 11 |
| 6 | [PostgreSQL and SQL, zero to deep](guides/g06-postgresql.md) | Lesson 12 |
| 7 | [SQLAlchemy, asyncpg and Alembic](guides/g07-sqlalchemy.md) | Lesson 13 |
| 8 | [Redis and arq, zero to deep](guides/g08-redis-arq.md) | Lesson 16 |
| 9 | [RAG from zero](guides/g09-rag-zero.md) | Lesson 19 |
| 10 | [Embeddings and pgvector](guides/g10-embeddings-pgvector.md) | Lesson 22 |
| 11 | [Search that finds: trigrams, hybrid and reranker](guides/g11-hybrid-search.md) | Lesson 22 |
| 12 | [Language models and prompts](guides/g12-language-models.md) | Lesson 24 |
| 13 | [Is your RAG good? Measure it](guides/g13-rag-quality.md) | Lesson 29 |
| 14 | [TypeScript and React from zero](guides/g14-typescript-react.md) | Before lesson 33 |
| 15 | [Next.js, two languages and Tailwind](guides/g15-nextjs.md) | Lesson 33 |
| 16 | [Tests from zero: pytest and Vitest](guides/g16-testing.md) | Lesson 40 |
| 17 | [The rest of the toolbox, and the map of everything](guides/g17-toolbox.md) | Any time |
| 18 | [Docker, zero to deep](guides/g18-docker.md) | Before lesson 07 |
| 19 | [Build your first backend in four steps](guides/g19-first-app.md) | Before Part 3 |
| 20 | [Voice, from sound to a phone-like talk](guides/g20-voice.md) | After lesson 37 |

### Deep dives

Read them after the part they belong to.

| Page | Read after |
|---|---|
| [How fast is the API?](deep-dives/d1-how-fast-is-the-api.md) | Part 3 |
| [Many people at once (load)](deep-dives/d2-many-people-at-once.md) | Part 6 |
| [How a web page loads](deep-dives/d3-how-a-page-loads.md) | Lesson 33 |
| [How bundling works](deep-dives/d4-how-bundling-works.md) | Lesson 35 |
| [How we keep the design documents](deep-dives/d5-how-we-keep-the-design-documents.md) | Part 1 |
| [Every connection in Kothok](deep-dives/d6-every-connection.md) | Part 0, and again before Part 9 |

## 5. mini-kothok: the same product, small

```
 1 api ─► 2 database + RLS ─► 3 worker ─► 4 search + chat ─► 5 cache + timing
                                                                   │
 9 change + retest ◄─ 8 widget + handoff ◄─ 7 test runs + score ◄─ 6 facts + approval + versions
```

Each step is a Git tag (`mini-step-1` to `mini-step-9`), so you can see exactly what each step added.

## 6. Suggested speed

One lesson takes 30 to 90 minutes. Two parts a week is a good speed. If you only have one day, read 01, 03, 08, 13, 21, 23, 27, 32 and 42.
