# Lesson 03: A tour of the finished Kothok

**Feature:** all · 📐 taught from the design

## What

A walk through the **complete** product: each feature F0 to F12, in the order data flows. You do not need to understand the details yet. You need the map.

## Why

When you learn one small piece later, you will know where it belongs.

## Picture

<!-- viz:03 -->

```
        KNOWLEDGE IN                    ANSWERS OUT                 CUSTOMERS
 ┌──────────────────────────┐   ┌──────────────────────┐   ┌──────────────────────┐
 │ F2 sources: site, files  │   │ F4 answer engine     │   │ F8 chat widget       │
 │ F3 facts, approval,      ├──►│ F5 agent versions    ├──►│ F9 voice             │
 │    releases              │   └─────────┬────────────┘   │ F10 conversations,   │
 └────────────▲─────────────┘             │                │     handoff          │
              │                 ┌─────────▼────────────┐   └──────────┬───────────┘
              │                 │ VERIFICATION         │              │ unanswered
              │                 │ F6 pretend callers   │              │ questions
              │                 │ F7 grades, score     │              │
              │                 │ F11 Bangla benchmark │              │
              │                 └──────────────────────┘              │
              └───────── F12 website changed ◄────────────────────────┘

 Under everything:  F0 foundation (Docker, database, CI)   F1 sign-in and workspaces
```

## Step by step: every feature in one line

| Feature | What it does | Lesson |
|---|---|---|
| F0 Foundation | Docker, database, API skeleton, CI, first thin slice | 07 to 13, 40 |
| F1 Sign-in, workspaces | Google login, roles owner / staff / reviewer | 14 |
| F2 Sources | Files and websites in; clean chunks out | 15 to 19 |
| F3 Facts and approval | Find facts, gaps and conflicts; a person approves; numbered releases | 20, 21 |
| F4 Answer Engine | Find evidence and answer, or say "not sure" | 22 to 24, 26 to 28 |
| F5 Agent builder | Name, tone, rules, versions, publish, restore | 25 |
| F6 Test suite | Make questions and play pretend customers | 30 |
| F7 Grading | Mark the answers, Readiness Score, gates, report | 31, 32 |
| F8 Widget | One line of code on the shop's website | 34, 35 |
| F9 Voice | Speech in, speech out, about 1.2 to 1.4 seconds | 36, 37 |
| F10 Conversations | Save chats, call a human, collect unanswered questions | 38 |
| F11 Benchmark | Choose AI models with a Bangla exam, not by feeling | 29 |
| F12 Monitoring | Notice website changes, approve, retest, publish | 39 |
| REL Release | Rehearse, deploy, back up, load test | 43, 44 |

## What the owner sees

The dashboard has these pages: **sources, facts, agent, tests, conversations, handoffs, settings**. They follow the same order as the picture. That is not an accident: the menu teaches the owner the flow.

## Four programs, one code

The backend is **one** Python package, started in four ways:

| Program | Job | Speed class |
|---|---|---|
| `api` | Dashboard and chat | Fast |
| `voice-agent` | Live calls | Fastest |
| `worker` | Crawling, parsing, tests, grading | Slow is OK |
| `scheduler` | Nightly backups and cleanup | Nobody waits |

They are separate so a big test run can never make a caller wait.

## In Kothok

- All features with IDs: [feature-plan.md](../../../kothok/docs/00-overview/feature-plan.md)
- The architecture picture: [architecture.md §4](../../../kothok/docs/02-architecture/architecture.md)
- What is already in code: search `🧱` in the [syllabus](../../SYLLABUS.md)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-03 -->

## Practice

- 🟢 Cover the table. Say what F3, F7 and F12 do.
- 🟡 Draw the picture from memory. Compare. Which arrow did you forget?
- 🔴 The owner changes the price from 60 to 70. List every feature that must act before a customer hears "70".

<details><summary>Answer for 🔴</summary>

F12 finds the change → F3 approval and a new release → F5 new agent version → F6 test run → F7 score and gates → owner publishes in F5 → F4 answers from the new release → F8/F9 deliver it. The cache in F4 must not give the old "60".
</details>

## Check yourself

<details><summary>Why is F11 (benchmark) needed at all?</summary>

Model makers publish English scores. Kothok needs to know who understands "Dhaka te delivery koto?" on a phone line.
</details>

## Summary

Knowledge goes in (F2, F3), answers come out (F4, F5), they are proved (F6, F7, F11), customers use them (F8 to F10), and changes start the circle again (F12).

---

← [02 How programs talk](../part-0-big-picture/02-how-programs-talk.md) · [Syllabus](../../SYLLABUS.md) · [04 From idea to issue](../part-1-planning/04-from-idea-to-issue.md) →
