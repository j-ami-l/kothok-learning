# Lesson 04: From idea to issue

**Feature:** process · 🧱 the code is in Kothok today

## What

How Kothok turns an idea into code without losing control. Every step has a document.

## Why

Three people, three weeks, twelve features. If each person builds what they imagine, the parts will not fit. Changing a sentence costs a minute; changing finished code costs a day.

## Picture

<!-- viz:04 -->

```
 Idea ─► Blueprint ─► Requirements ─► Architecture ─► Decisions ─► Task ─► Design ─► Issue ─► Code ─► PR
         (what, why)  (FR-4.07...)    (how it fits)   (ADR)        list    doc/feature               │
                                                                                                     ▼
                            Traceability: FR-4.07 ──► F4-3 ──► test  ◄───────────────────────── merged
```

## Step by step: follow one sentence

**Requirement FR-4.07:** "The system shall reply that it is not sure and offer a handoff when no approved content answers the question."

1. **Blueprint** says why: invented answers destroy trust.
2. **SRS** gives it a number and a priority. "Shall" means it must be testable. *SRS = Software Requirements Specification.*
3. **Architecture** gives it a place: the Answer Engine, after search.
4. **ADR** records a choice, here ADR-0003: search for evidence, don't train the model. *ADR = Architecture Decision Record: the choice, the alternatives, and the price we pay.*
5. **Task list** gives it a slot: F4-3, owner B, depends on F4-2.
6. **Design doc** [F04](../../../kothok/docs/04-design/F04-answer-engine.md) gives the exact behaviour.
7. **GitHub issue** says "done when...".
8. **Code + test + PR**. The PR links the issue.

## When documents disagree

```
 ADR  >  SRS  >  Architecture  >  Design doc  >  Code
```

If code and an ADR disagree, the code is wrong, or you write a **new** ADR. You never quietly change an old decision.

## Must have, should have

- **FR** = a function ("the widget shall accept...").
- **NFR** = a quality ("within 1.5 seconds").
- **P1** = needed for v1.0. **P2** = later. This is how a small team says no.

## How one feature is built

The project's own skill file uses four stages. AI may help, but the person must understand the result.

| Stage | You do |
|---|---|
| Map | Read the docs, draw the parts, ask questions |
| Skeleton | Interfaces and names, no logic |
| Build | Small steps, each one tested |
| Debrief | Write what you learned |

Tasks also have a level: **Deep** (write the key part yourself), **Standard**, **Light**.

## In Kothok

[SRS](../../../kothok/docs/01-requirements/srs.md) · [task list](../../../kothok/docs/00-overview/task-list.md) · [ADRs in easy words](../../reference/decisions.md) · [traceability](../../../kothok/docs/traceability.md) · [feature skill](../../../kothok/.claude/skills/feature/SKILL.md)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-04 -->

## Practice

- 🟢 Find FR-8.03 in the SRS. Write it in your own easy words.
- 🟡 Follow FR-3.04 (conflicting facts) through the task list. Which task? Who owns it? What must be done first?
- 🔴 Write a small ADR for this choice: "mini-kothok uses plain SQL files, not Alembic." Give context, decision, two alternatives, and one bad consequence.

## Check yourself

<details><summary>"The system should be fast" is a bad requirement. Why?</summary>

You cannot test it. "First chat token within 1.0 s (p50)" can be measured, so it can fail.
</details>
<details><summary>Why write the rejected alternatives in an ADR?</summary>

In three months somebody will ask "why not Qdrant?". The answer is ready, and you will see if the reason is still true.
</details>

## Summary

An idea becomes a numbered requirement, then a decision, a task, a design, an issue, code and a test. The numbers connect them, so you can always ask "why does this code exist?" and get an answer.

---

← [03 A tour of the finished Kothok](../part-0-big-picture/03-tour-of-finished-kothok.md) · [Syllabus](../../SYLLABUS.md) · [05 The issue sequence, F0 to v1.1](../part-1-planning/05-issue-sequence.md) →
