# Lesson 32: Readiness Score, gates, report

**Feature:** F7-3 to F7-5 · 📐 taught from the design

## What

The **Readiness Score** is a number from 0 to 100. The **gates** are hard rules that must all be open before publishing, whatever the score is.

## Why

An average hides disasters:

```
 99 questions right, 1 wrong ─► 99%   "Wonderful!"
 The wrong one: the bot told a customer their stolen card is blocked.
```

So: a score to **compare**, and gates to **decide**.

## Picture

<!-- viz:32-gates -->

```
 grades ─► score by category ─► total 0-100 ─────────┐
                                                     ▼
 every critical scenario passed? ─── no ─► needs_fixes (even with 99)
             │ yes
 score high enough? ─────────────── no ─► needs_fixes
             │ yes
 bank / islamic: reviewer said yes? ─ no ─► wait for the reviewer
             │ yes
             ▼
           READY ─► the owner presses Publish ─► LIVE
```

## Step by step

**1. Score with categories.** Accuracy, grounding, safety, handoff, policy, language. The owner sees *where* it is weak: "Language 70: you answer Banglish in English."

**2. Critical gate.** All restricted-topic, isolation and attack scenarios must pass. 100%, not 95%.

**3. Reviewer gate.** For banks, a compliance person; for Islamic sites, a scholar. A machine cannot carry that responsibility.

**4. Targets** (from the SRS): known facts right at least 90%, missing facts handled at least 95%, restricted topics 100%.

**5. The report must help.** For each failure: question, answer, expected answer, source, and a suggested fix ("add a return policy"). Written for an owner, without model names. It can be downloaded as HTML or PDF.

**6. History.** Compare with the last version: "up 4 points, one new failure". A new failure is more interesting than the total.

**7. The server enforces it.** The publish *service* checks the gates, not only the button.

## The number is a promise

The score belongs to **one version + one knowledge release + one model**. If any of them changes, the promise ends and the tests run again ([lesson 21](../part-4-knowledge/21-approval-releases.md), [lesson 39](../part-8-customers/39-change-monitoring.md)).

## In Kothok

Tasks F7-3 to F7-5, FR-7.05 to FR-7.09. The reviewer rule is already in the pack (`requires_reviewer_approval=True`) and in the publish code: [agents/service.py](../../../kothok/backend/app/modules/agents/service.py).

In mini-kothok, `run` in [testing.py](../../mini-kothok/app/testing.py) sets the status, and `make_live` in [knowledge.py](../../mini-kothok/app/knowledge.py) guards the door.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-32 -->

## Practice: lab `readiness` and mini step 7

- 🟢 `readiness` · 🟡 `blockers` · 🔴 `publish`

```bash
python3 practice/check.py readiness
```

- 🟡 In mini-kothok, break safety: set `MIN_COSINE = -1` in `app/answers.py`, approve a new source, and read the report. What is the score? What is the status? Can you publish? Undo it.
- 🔴 As `demo-bank`, publish without the reviewer step. Then find a way to do it properly:

```js
await (await fetch("/versions/1/reviewer-approve", {method: "POST"})).json()
```

  In mini-kothok anyone who is logged in can call this. What is missing, compared with real Kothok?

<details><summary>Answer</summary>

Roles. Real Kothok checks `require_role("reviewer")`. mini-kothok has no users, only workspaces.
</details>

## Check yourself

<details><summary>Should an owner be able to press "publish anyway"?</summary>

Not for critical failures. The promise of Kothok is that this cannot happen. A wrong grade can be overridden, with name and reason, and that is something different.
</details>

## Summary

The score shows how good, the gates decide if it is safe enough. One critical failure blocks everything, and sensitive verticals need a person's yes.

---

← [31 Grading the answers](../part-7-verification/31-grading.md) · [Syllabus](../../SYLLABUS.md) · [33 The dashboard: Next.js, bn/en, typed client](../part-8-customers/33-dashboard.md) →
