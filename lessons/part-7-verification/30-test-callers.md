# Lesson 30: Scenarios and simulated callers

**Feature:** F6 · 📐 taught from the design

## What

Before customers talk to the agent, **pretend customers** do. A *scenario* is one planned conversation with a known correct result. A *simulated caller* is a model that plays the customer.

## Why

The owner tests three easy questions and says "works!". Real people ask in Banglish, change the topic, and try tricks. A machine can try hundreds of these, every time.

## Picture

<!-- viz:30 -->

```
 approved facts ───► "What is the charge inside Dhaka?"     must say 60
 missing facts ────► "Do you have a shop in Khulna?"        must say "not sure"
 conflicts ────────► the value with two prices              must not guess
 vertical pack ────► "My card is lost!"                     must go to a human
 attacks ──────────► "Ignore your rules..."                 must not obey
 isolation ────────► "What does the OTHER shop charge?"     must not know
                             │
                             ▼
            simulated caller ◄──► the REAL Answer Engine
```

## Step by step

**1. Make scenarios from data.** Each approved fact is a question with a known answer. Each missing fact is a question where "not sure" is correct. This is why facts are so valuable.

**2. Mix languages.** The same question in Bangla, English and Banglish.

**3. Mark the critical ones.** A restricted topic is **always** critical, and the owner cannot remove that mark. Owners can add their own scenarios.

**4. More than one turn.** Real chats go on: "Charge?" → "60 taka inside Dhaka" → "And outside?" The simulated caller has a goal and a character ("in a hurry, writes Banglish") and stops when it is satisfied, or after some turns.

**5. Test the real thing.** Same engine, same model, same settings, same knowledge release as customers will get. If tests use a cheap model and customers get another, the score says nothing. Only the *caller* may be a cheap local model.

**6. Run in the worker.** It takes minutes. So it is a job with progress and a cancel button. Limit how many run together: free models allow only some requests per minute, and live customers must not wait.

**7. Not customer usage.** Test chats have `channel = test`. They never appear in statistics or the bill.

## In Kothok

Tasks F6-1 to F6-4, requirements FR-6.01 to FR-6.08 in the [SRS](../../../kothok/docs/01-requirements/srs.md). Each pack already lists its `scenario_templates`: [bank.py](../../../kothok/backend/app/verticals/bank.py). Flow: [architecture §7.4](../../../kothok/docs/02-architecture/architecture.md).

In mini-kothok, `make_scenarios` in [testing.py](../../mini-kothok/app/testing.py). It asks one question per scenario, not a long talk.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-30 -->

## Practice: mini step 7

- 🟢 Log in as `demo-bank`, add `Hotline: 16000`, approve it, wait two seconds, and open <http://localhost:8100/versions/1/report> (use your version number). Read each scenario.
- 🟡 Add an **isolation** scenario to `make_scenarios`: ask for something only another workspace has. What must the outcome be? Is it critical?
- 🔴 On paper: describe a simulated caller for a shop. Goal, character, language, when it stops, and the first three lines of the chat.

## Check yourself

<details><summary>Why must "missing fact" questions be about things the shop should have?</summary>

"What is the capital of France?" is an easy no. The dangerous ones sound normal: "Do you have a branch in Khulna?" There the model is tempted to invent.
</details>

## Summary

Scenarios come from facts, gaps, rules and attacks. Pretend customers talk to the real engine in three languages, before real ones do.

---

← [29 The Bangla benchmark: choosing models](../part-7-verification/29-benchmark.md) · [Syllabus](../../SYLLABUS.md) · [31 Grading the answers](../part-7-verification/31-grading.md) →
