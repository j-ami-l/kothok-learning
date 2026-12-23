# Lesson 29: The Bangla benchmark: choosing models

**Feature:** F11 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 13: Is your RAG good? Measure it](../../guides/g13-rag-quality.md)

## What

A **benchmark** is a fixed exam. Every candidate model gets the same questions, and we compare marks, speed and price.

## Why

Companies publish great scores, for English. Kothok needs to know: who understands `Dhaka te delivery koto lagbe?` spoken on a cheap phone? Nobody publishes that. So we make our own exam ([ADR-0005](../../../kothok/docs/03-decisions/adr/0005-hybrid-llm-hosting.md)).

## Picture

<!-- viz:29 -->

```
 fixed questions ──┬─► model A ─► marks, ms, price ─┐
 correct answers   ├─► model B ─► marks, ms, price ─┼─► table ─► choose ─► config
 fixed passages ───┴─► model C ─► marks, ms, price ─┘
```

## Step by step

**1. A good dataset.** Real wording, all three languages, all three verticals, easy and hard ones, and questions that have **no** answer. Kothok's first set has 27 questions and 11 passages.

**2. What to measure for each part:**

| Part | Measure |
|---|---|
| Search / embedding | Is the right passage in the top results? (*recall*) |
| LLM | Correct value? "Not sure" when it should be? Good Bangla? |
| STT | **Word error rate**: wrong words out of 100 |
| TTS | People listen: natural? Names said correctly? |
| All | Milliseconds and price |

**3. Never look at only the total.** 90% can hide "English 100%, Banglish 70%". Split by language and vertical.

**4. Compare fairly.** Same questions, same prompt, same settings. Note the date and exact model name, because providers change models.

**5. Don't teach to the exam.** If you change the prompt until these 27 questions pass, you learned only these 27. Keep some questions secret and use them at the end.

**6. Use the result for cut-off numbers too**: the minimum similarity for "not sure", the 0.92 of the semantic cache. A number without measurement is a guess.

**7. Run it again later.** Did something get worse? That is a **regression**.

## In Kothok

[benchmark/](../../../kothok/benchmark/README.md) (dataset and runner) · results: [benchmark.md](../../../kothok/docs/09-quality/benchmark.md) · learning note: [F11](../../../kothok/docs/11-learning/F11-bangla-benchmark.md)

After the choice, F11-4 connects the real providers behind the same interfaces ([lesson 23](../part-5-answers/23-grounded-answers.md)). The rest of the code does not notice.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-29 -->

## Practice: lab `benchmark`

- 🟢 `contains_answer` · 🟡 `accuracy_by` · 🔴 `got_worse`

```bash
python3 practice/check.py benchmark
```

🔴 Write five benchmark questions for a bank: one Bangla, one English, one Banglish, one without an answer, one that must go to a human. Write the expected result for each.

## Check yourself

<details><summary>Model A: 94%, 900 ms. Model B: 91%, 350 ms. Which one for voice?</summary>

Probably B. The budget for the first word is 400 ms, and 900 ms breaks it. But first look at the 9% wrong: if they are invented prices, neither is good enough.
</details>

## Summary

Choose models with your own exam in your own language. Split the results, keep the exam fair, and repeat it when something changes.

**Go deeper, from zero:** [Guide 13: Is your RAG good? Measure it](../../guides/g13-rag-quality.md)

---

← [28 Cache, fact lookup, reranker](../part-6-latency/28-cache-facts-rerank.md) · [Syllabus](../../SYLLABUS.md) · [30 Scenarios and simulated callers](../part-7-verification/30-test-callers.md) →
