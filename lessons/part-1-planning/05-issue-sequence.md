# Lesson 05: The issue sequence, F0 to v1.1

**Feature:** process · 🧱 the code is in Kothok today

## What

Kothok has 64 tasks. This lesson shows their order, and *why* that order.

## Why

Some work must wait: you cannot search chunks before chunks exist. If the order is wrong, people sit and wait, or build on something that changes next week.

## Picture

<!-- viz:05 -->

```
 F0 foundation ──► F1 sign-in ─────────────────────────────► F8 widget ──► F9 voice ──► REL
      │                                                        ▲
      ├──► F2 sources ──► F3 facts + releases ──► F12 changes  │
      ├──► F4 answer engine ───────────────────────────────────┤
      ├──► F5 agent builder ──► F6 tests ──► F7 grading ───────┘
      └──► F11 benchmark (runs beside everything)
```

## Step by step: the five ideas behind the order

**1. Foundation first (F0).** Docker, database, CI and the API skeleton. Everybody needs them.

**2. A thin slice early (F0-10).** Before any feature is real, one question goes from the browser through the API and back. All parts are fake but **connected**.

```
 Thick layers (bad):   all database ─► all backend ─► all frontend ─► it does not fit!
 Thin slice (good):    one tiny path through all layers ─► then make each part real
```

**3. Contract first.** The first task of a feature (F3-1, F6-1, F10-1) is the design and the API shape. After that, two people can work at the same time against the same shape.

**4. Stubs.** A *stub* is a fake that has the right shape. The `current_knowledge_release` function returns `1` today, so F4 did not wait for F3.

**5. Correct, then measured, then fast.** F4-3 answers, F4-4 measures, F4-5 and F4-6 make it faster.

## Who does what

| Person | Area | Features |
|---|---|---|
| A | Data and infrastructure | F2, F3, F10, F12, deployment |
| B | Runtime and security | F1, F4, F8 backend, F9 |
| C | Agent and verification | F5, F6, F7, F11, widget bundle |

## The critical path

The **critical path** is the longest line of tasks that must happen one after another. More people cannot make it shorter. In Kothok's list it has **21 tasks**:

```
 F0-1 F0-2 F0-3 F0-5 F0-8 F0-10 ─► F5-1 F5-2 ─► F6-1 F6-2 F6-3 ─► F7-1 F7-2 F7-3
   ─► F8-1 F8-2 F8-3 ─► F9-2 ─► REL-3 REL-1 REL-2
```

A stub can cut it: the task list says F8-1 may start with "a seed version marked Ready". That one sentence lets the widget start before grading is done.

## In Kothok

- [task-list.md](../../../kothok/docs/00-overview/task-list.md): every task, owner, learning level, dependencies
- [team-lead-guide.md](../../../kothok/docs/00-overview/team-lead-guide.md): what to cut first if time runs out
- Release steps: weekly tags on `main`, `v1.0` for the demo, `v1.1` for P2 items

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-05 -->

## Practice: lab `issues`

The file [tasks.json](../../practice/issues/tasks.json) holds the real tasks and dependencies.

- 🟢 `can_start`: which tasks are free now?
- 🟡 `build_order`: one order that never breaks a dependency.
- 🔴 `longest_chain`: find the critical path yourself.

Edit [exercise.py](../../practice/issues/exercise.py), then:

```bash
python3 practice/check.py issues
```

## Check yourself

<details><summary>Why is F11-1 (benchmark dataset) allowed so early?</summary>

It does not need our code, only questions and correct answers. Its result (which models?) is needed later, so starting early removes a wait.
</details>
<details><summary>A fourth person joins. Does the project finish 25% sooner?</summary>

No. The critical path stays one after another. A new person helps only with tasks outside it, and also needs time to learn.
</details>

## Summary

Order comes from dependencies. A thin slice, contracts and stubs let people work at the same time. The critical path decides the earliest finish.

---

← [04 From idea to issue](../part-1-planning/04-from-idea-to-issue.md) · [Syllabus](../../SYLLABUS.md) · [06 Git, step by step](../part-1-planning/06-git.md) →
