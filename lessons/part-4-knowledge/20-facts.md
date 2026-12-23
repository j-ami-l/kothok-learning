# Lesson 20: Facts: extract, missing, conflicting

**Feature:** F3-2, F3-3 · 📐 taught from the design

## What

A **fact** is one small, exact piece of truth: `delivery charge inside Dhaka = 60 taka`, with proof of where it was read.

Kothok also finds what is **missing** and what is in **conflict**.

## Why

Chunks are good for long answers ("explain the return policy"). For a price you want an exact value, not a paragraph. Facts give:

- instant answers without a model ([lesson 28](../part-6-latency/28-cache-facts-rerank.md)),
- test questions with known correct answers ([lesson 30](../part-7-verification/30-test-callers.md)),
- a list the owner can check in five minutes.

## Picture

<!-- viz:20 -->

```
 chunks ─► model fills a form ─► our code checks ─► facts (pending)
                                      │
            expected list ────────────┼─► not found?        ─► "missing"
            other sources ────────────┴─► different value?  ─► "conflict"
```

## Step by step

**1. Start from a form, not from "find everything".** Each vertical has a list of expected facts. For a shop: delivery charge inside and outside Dhaka, return days, payment methods, support hours. The model fills in the form. This is called **structured output**: the reply must be JSON with exactly these fields.

**2. Ask for proof.** For each value the model must copy the sentence it read (the *snippet*).

**3. Check with normal code.** Models invent. So:

```
 Is the snippet really in the source text?   no ─► throw the fact away
 Is the value really in the snippet?         no ─► throw the fact away
```

This is a pattern for the whole project: **the model suggests, code decides.**

**4. Missing.** `expected − found`. The owner sees "No return policy found". They can add it by hand. Without this list, the first person to notice would be a customer.

**5. Conflict.** Same fact, different values, both still valid. First make values comparable: `৬০ টাকা`, `60 Taka` and `Tk. 60` are equal. Then:

```
 delivery inside Dhaka:   60 (website)   ↔   80 (old PDF)     ─► the owner chooses
```

The system must **never** choose by itself, not even "the newest". The new file may be a draft.

**Careful:** "60 inside Dhaka" and "120 outside Dhaka" is no conflict. They are two facts. A good name for each fact matters more than a clever comparison.

## In Kothok

Requirements FR-3.01 to FR-3.04 in the [SRS](../../../kothok/docs/01-requirements/srs.md), tasks F3-1 to F3-3. The rules per vertical start in [verticals/](../../../kothok/backend/app/verticals/base.py).

In mini-kothok, [knowledge.py](../../mini-kothok/app/knowledge.py): `extract` finds `name: value` lines, and `review` returns changes, conflicts and missing facts.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-20 -->

## Practice: lab `facts` and mini step 6

- 🟢 `supported` · 🟡 `find_missing` · 🔴 `find_conflicts`

```bash
python3 practice/check.py facts
```

Then in mini-kothok (`blue-shop`), add two sources: `Gift wrap: 20 taka` and `Gift wrap: 30 taka`. Look at the Review list. Approve the first, then the second. What does the system say?

## Check yourself

<details><summary>Why check the snippet with code, when the model is usually right?</summary>

"Usually" means 3 wrong prices in 100. The check costs almost nothing and removes invented text completely.
</details>
<details><summary>What can this check NOT find?</summary>

A real sentence with the wrong meaning: "Last year delivery was 40 taka". The text exists, but the fact is old. That is why a person approves.
</details>

## Summary

Facts are exact values with proof. The model suggests them, code checks them, and the system shows gaps and conflicts. A person decides what is true.

---

← [19 Chunking](../part-4-knowledge/19-chunking.md) · [Syllabus](../../SYLLABUS.md) · [21 Approval and knowledge releases](../part-4-knowledge/21-approval-releases.md) →
