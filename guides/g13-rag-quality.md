# Guide 13: Is your RAG good? Measure it

**For:** you read guides 9 to 12 · **Practice:** lab `rag`

## What

You tried five questions and the answers looked good. That is not proof. This guide shows how to give your search and your answers **numbers**.

## Why

You change the chunk size. One question gets better. Did three others get worse? Without a fixed set of questions you will never know. With one, you can change things without fear, like code with tests.

## Picture

```
 fixed questions ─► search ─► right chunk found?      ─► recall, MRR        (cheap, no model)
        │                          │
        │                          ▼
        └──────────► whole engine ─► answer right?     ─► accuracy
                                   ─► only from context? ─► grounding
                                   ─► "not sure" when it should? ─► refusals
```

## Level 1: zero

**1. Make a golden set.** A list of questions, each with the right chunk and the right fact:

| Question | Right chunk | Must contain |
|---|---|---|
| ঢাকার ভিতরে ডেলিভারি চার্জ কত? | c-101 | 60 |
| delivery charge koto? | c-101 | 60 |
| Can I return after 10 days? | c-103 | 7 |
| Do you sell helicopters? | none | "not sure" |

Thirty good questions are better than none. Use three kinds of language: Bangla, English, Banglish. And put in questions **without** an answer.

**2. Recall: did we find it?** "The right chunk is among the first 8" in 27 of 30 questions: recall@8 = 0.90. If it is not found, no model can save the answer. So this is the first number to look at.

## Level 2: medium

**3. MRR: how high did it stand?** Place 1 gives 1 point, place 2 gives 1/2, place 4 gives 1/4, not found gives 0. The average is the *Mean Reciprocal Rank*. A reranker should improve MRR; it cannot improve the recall of the first search.

**4. Two numbers show where to repair.**

| Recall | MRR | Meaning | Repair |
|---|---|---|---|
| low | low | We don't find it | reading, chunks, embedding model |
| high | low | Found, but far down | reranker, RRF |
| high | high | Search is fine | if answers are bad: prompt or model |

**5. Then grade the answers.** Correct (contains the fact), grounded (nothing outside the context), refused rightly. Code checks first, a second model afterwards ([lesson 31](../lessons/part-7-verification/31-grading.md)).

## Level 3: deep

**6. The two mistakes are not equally bad.**

| | We know it | We don't know it |
|---|---|---|
| Agent answers | ✓ | ✕ **invented**: a customer trusts a wrong price |
| Agent says "not sure" | a pity: a human must help | ✓ |

**7. Choose the minimum similarity with numbers.** This is Kothok's open `TODO`: below which similarity should the agent say "not sure"? Do not choose 0.7 because it looks nice. Give both mistakes a price, for example 5 and 1, and try every limit:

```
 best similarity   0.90  0.80  0.60  0.55  0.20
 do we know it?    yes   yes   NO    yes   NO

 minimum 0.55 → answers the 0.60 question:  1 invented answer   cost 5
 minimum 0.80 → refuses the 0.55 question:  1 needless refusal  cost 1   ◄ better
```

That is the third task of lab `rag`.

**8. Don't learn the exam by heart.** If you tune chunk size, limits and prompt on the same 30 questions, they will look perfect, and real customers will not. Keep some questions apart and use them only at the end.

**9. One change at a time.** Write a table: date, what changed, recall, MRR, accuracy, p95 time. Change chunk size and model together, and you will not know which one helped.

**10. Quality has a price in time.** A reranker brings +0.05 MRR and costs 120 ms. Good for chat? For voice? The table decides, not the feeling ([lesson 29](../lessons/part-7-verification/29-benchmark.md)).

**11. After the launch, real questions are the best teachers.** Every "not sure" goes to a list. The owner adds the missing knowledge, and the question goes into the golden set. So the exam grows with real life ([lesson 38](../lessons/part-8-customers/38-conversations-handoff.md), [lesson 39](../lessons/part-8-customers/39-change-monitoring.md)).

**12. Small numbers shake.** 27 of 30 right is 90%. One question more or less is 3%. With 30 questions, a difference of 3% means nothing. Use more questions before you believe a small improvement.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g13 -->

## Practice: lab `rag`

- 🟢 `recall_at_k` · 🟡 `mean_reciprocal_rank` · 🔴 `best_minimum`

```bash
python3 practice/check.py rag
```

- 🔴 Write a golden set of ten questions for mini-kothok's red shop and note the results by hand. Then change `MIN_COSINE` in `mini-kothok/app/answers.py`, and note them again.

## Check yourself

<details><summary>Recall@8 is 0.95, but the answers are often wrong. Where do you look?</summary>

At the order (MRR), then at the prompt and the model. The search did its job.
</details>
<details><summary>Why must the set contain questions without an answer?</summary>

An agent that always answers would get full marks otherwise. Saying "not sure" at the right time is half of Kothok's idea.
</details>

## Summary

Make a fixed set of questions. Measure the search first (recall, MRR), then the answers. Give wrong answers and needless refusals a price, and let the numbers choose the limits.
