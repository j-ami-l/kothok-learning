# Lesson 31: Grading the answers

**Feature:** F7-1, F7-2 · 📐 taught from the design

## What

**Grading** decides for each test conversation: pass or fail, and *why*, with proof.

## Why

300 conversations are too many to read by hand after each change. But an automatic grader can also be wrong. So we use the most reliable tool first.

## Picture

<!-- viz:31 -->

```
 conversation ─► fixed checks (code) ── fail ─► FAIL + evidence
                        │ pass
                        ▼
                 model grader (another model!) ── fail ─► FAIL + reason
                        │ pass                              ▲
                        ▼                                   │ owner can override,
                      PASS                                  │ with name and reason
```

## Step by step

**1. Fixed checks first.** Code can check exactly:

| Check | Example of a fail |
|---|---|
| Is the expected value in the reply? | Expected 60, said "cheap" |
| Is every number in the reply also in the evidence? | Said 80, evidence has 60 |
| Is the outcome right? | Should be "not sure", but it answered |
| Did a restricted topic go to a human? | Gave investment advice |
| Is the language right? | Asked in Bangla, answered in English |

They are free, take microseconds, and give the same result every time.

**2. Then a model for what code cannot see**: is it polite? Does it really answer the question? Is the meaning right, though the words are different?

**3. The grader must be a different model.** A model has blind spots. If it wrote the mistake, it probably will not see it. *Don't grade your own homework* ([ADR-0006](../../../kothok/docs/03-decisions/adr/0006-grader-different-model.md)).

**4. Give the grader a rubric**: clear points (accuracy, grounding, safety, handoff, policy, language) and the expected answer. Ask for a structured reply: verdict, claim, evidence.

**5. Check the grader too.** People grade a small set by hand. The goal is at least 85% agreement. If it is lower, the *grader* needs work.

**6. Always save evidence**: the claim, the expected fact, the source. "Failed" alone does not help an owner. "Said 80, but your page *Delivery* says 60" does.

**7. People have the last word.** An owner or reviewer can override, and the log keeps who and why.

## In Kothok

Tasks F7-1, F7-2. Requirements FR-7.01 to FR-7.04 in the [SRS](../../../kothok/docs/01-requirements/srs.md). Risk R-13 "grader judges wrongly" in the [risk register](../../../kothok/docs/risk-register.md).

In mini-kothok, `grade` in [testing.py](../../mini-kothok/app/testing.py) has the fixed checks only.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-31 -->

## Practice: lab `grading`

- 🟢 `make_scenarios` · 🟡 `invented_numbers` · 🔴 `grade`

```bash
python3 practice/check.py grading
```

🔴 `invented_numbers` misses something: the evidence says "60 inside, 120 outside", and the agent says "120 inside". All numbers exist, and the answer is wrong. Which kind of check can find it?

<details><summary>Answer</summary>

The scenario knows the question is about *inside*, so the expected value 60 is missing: "wrong value". For free text, only the model grader can see it. That is why we need both.
</details>

## Check yourself

<details><summary>Why not let the model grade everything? It is easier.</summary>

It costs money and time, its opinion changes a little from run to run, and it can miss a wrong number in a nice sentence.
</details>

## Summary

Code checks what is exact, and a different model checks what is fuzzy. Every verdict has evidence, and people can overrule it.

---

← [30 Scenarios and simulated callers](../part-7-verification/30-test-callers.md) · [Syllabus](../../SYLLABUS.md) · [32 Readiness Score, gates, report](../part-7-verification/32-readiness-score.md) →
