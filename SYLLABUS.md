# Syllabus

**Written:** 2026-12-23, from Kothok `dev` at commit `78351c9`.

## 1. How this order was chosen

First the real project was read: code, 26 decision records, requirements, 45 GitHub issues and the commit history. Then one question set the order:

> **What must you already know before this part makes sense?**

```
 Part 0  Big picture        "What are we building?"
    │
 Part 1  Planning + Git     "How does an idea become an issue, then code?"
    │
 Part 2  Docker             "How does it all start with one command?"
    │
 Part 3  Backend            "How does one request travel safely?"
    │
 Part 4  Knowledge in       "How does a PDF become searchable text?"
    │
 Part 5  Answers out        "How does a question become a true answer?"
    │
 Part 6  Latency            "How do we make it fast, and prove it?"
    │
 Part 7  Frontend           "What does the user see?"
    │
 Part 8  Quality            "How do we know it is correct?"
    │
 Part 9  Whole system       "Now put everything together."
```

Why this order works:

- It follows **one piece of data**: a document goes in (Part 4), an answer comes out (Part 5).
- It is close to **the order the team built it** (F0 → F1 and F2 → F4 → F5), so the Git history matches the lessons.
- Speed comes **after** correctness. The project does the same: F4-4 (measure) comes before F4-5 (make faster).
- System design is **last**, because now every box in the diagram is something you have already touched.

## 2. Every lesson has the same shape

```
 What ──► Why ──► Picture ──► Step by step ──► In real Kothok ──► Practice ──► Check yourself ──► Summary
```

Practice has three levels: 🟢 basic (follow it) · 🟡 medium (change it) · 🔴 deep (design, break or measure it).

## 3. The lessons

| # | Lesson | Feature | Practice |
|---|---|---|---|
| | **Part 0: Big picture** | | |
| 01 | [What is Kothok?](lessons/part-0-big-picture/01-what-is-kothok.md) | all | on paper |
| 02 | [How programs talk](lessons/part-0-big-picture/02-how-programs-talk.md) | F0 | terminal |
| 03 | [Kothok today: real, fake, planned](lessons/part-0-big-picture/03-kothok-today.md) | all | reading code |
| | **Part 1: Planning and Git** | | |
| 04 | [From idea to issue](lessons/part-1-planning/04-from-idea-to-issue.md) | process | on paper |
| 05 | [The issue sequence](lessons/part-1-planning/05-issue-sequence.md) | process | `05-issues` |
| 06 | [Git, step by step](lessons/part-1-planning/06-git.md) | F0-1 | git playground |
| | **Part 2: Docker** | | |
| 07 | [Docker basics](lessons/part-2-docker/07-docker-basics.md) | F0-2 | mini step 1 |
| 08 | [Docker Compose](lessons/part-2-docker/08-compose.md) | F0-2 | mini step 2 |
| 09 | [Kothok's Docker, line by line](lessons/part-2-docker/09-kothok-docker-tour.md) | F0-2 | reading, breaking |
| | **Part 3: Backend** | | |
| 10 | [Async: waiting without blocking](lessons/part-3-backend/10-async.md) | F0-9 | `10-async` |
| 11 | [The path of one request](lessons/part-3-backend/11-request-path.md) | F0-4 | mini step 2 |
| 12 | [Database and migrations](lessons/part-3-backend/12-database-migrations.md) | F0-3 | mini step 2 |
| 13 | [Tenant isolation with RLS](lessons/part-3-backend/13-tenant-isolation.md) | F0-5 | mini step 2 |
| 14 | [Sign-in, sessions, CSRF, roles](lessons/part-3-backend/14-auth.md) | F1 | `14-auth` |
| | **Part 4: Knowledge in** | | |
| 15 | [Uploads and file storage](lessons/part-4-knowledge/15-uploads-storage.md) | F2-3 | `15-uploads` |
| 16 | [Background jobs](lessons/part-4-knowledge/16-background-jobs.md) | F2-3 | `16-jobs`, mini step 3 |
| 17 | [Parsing and Bangla text](lessons/part-4-knowledge/17-parsing-bangla.md) | F2-3 | `17-bangla` |
| 18 | [Chunking](lessons/part-4-knowledge/18-chunking.md) | F2-5 | `18-chunking` |
| | **Part 5: Answers out** | | |
| 19 | [Hybrid search](lessons/part-5-answers/19-hybrid-search.md) | F4-1, F4-2 | `19-search`, mini step 4 |
| 20 | [Grounded answers and "not sure"](lessons/part-5-answers/20-grounded-answers.md) | F4-3, F0-7 | `20-prompt` |
| 21 | [Streaming chat](lessons/part-5-answers/21-streaming-chat.md) | F0-10, F4-7 | mini step 4 |
| 22 | [Agent versions and knowledge releases](lessons/part-5-answers/22-versions-releases.md) | F5, F3-6 | `22-releases` |
| | **Part 6: Latency** | | |
| 23 | [Measure first: p50, p95, budgets](lessons/part-6-latency/23-measuring.md) | F4-4 | `23-latency` |
| 24 | [Parallel work](lessons/part-6-latency/24-parallel.md) | F4-5 | `10-async` 🔴 |
| 25 | [Cache, fact lookup, reranker](lessons/part-6-latency/25-cache-facts-rerank.md) | F4-5, F4-6 | `25-cache`, mini step 5 |
| | **Part 7: Frontend** | | |
| 26 | [Next.js, two languages, typed client](lessons/part-7-frontend/26-frontend.md) | F0-6, F0-8 | `26-i18n` |
| 27 | [Bundle size](lessons/part-7-frontend/27-bundle-size.md) | F8 | `27-bundle` |
| | **Part 8: Quality** | | |
| 28 | [Tests and CI](lessons/part-8-quality/28-tests-ci.md) | F0-3 | mini tests |
| 29 | [Benchmark and verification](lessons/part-8-quality/29-verification.md) | F6, F7, F11 | `29-readiness` |
| | **Part 9: The whole system** | | |
| 30 | [System design, all together](lessons/part-9-system/30-system-design.md) | all | on paper |
| 31 | [Security as one picture](lessons/part-9-system/31-security.md) | all | `31-ssrf` |
| 32 | [Voice](lessons/part-9-system/32-voice.md) | F9 | budget sums |
| 33 | [Deployment and operations](lessons/part-9-system/33-deployment.md) | REL | backup drill |
| 34 | [What is still to build, and how](lessons/part-9-system/34-still-to-build.md) | F3, F6–F12 | mini design |
| 35 | [Final project](lessons/part-9-system/35-final-project.md) | all | build a feature |

## 4. Kothok features and where you learn them

| Feature | Lessons | Feature | Lessons |
|---|---|---|---|
| F0 Foundation | 06–13, 21, 26 | F7 Grading, Readiness | 29 |
| F1 Auth, workspaces | 14 | F8 Chat widget | 21, 27, 34 |
| F2 Sources | 15–18 | F9 Voice | 32 |
| F3 Facts, approval | 22, 34 | F10 Conversations, handoff | 34 |
| F4 Answer Engine | 19–21, 23–25 | F11 Benchmark | 29 |
| F5 Agent builder | 22 | F12 Change monitoring | 34 |
| F6 Test runs | 29 | REL Release | 33 |

## 5. Suggested speed

One lesson takes 30–90 minutes. Parts 0–2 fit in one week, Parts 3–4 in the next, Parts 5–6 in the third, and Parts 7–9 in the fourth. Slower is fine. If you only have one day, read 01, 03, 08, 13, 20, 24 and 30.
