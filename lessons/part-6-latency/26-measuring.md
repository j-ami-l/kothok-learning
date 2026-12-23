# Lesson 26: Measure first: p50, p95, budgets

**Feature:** F4-4 · 🧱 the code is in Kothok today

## What

**Latency** is the time a person waits. This lesson is about measuring it correctly *before* you change anything.

## Why

People guess wrong about slow code. Measure, and you find that our own code is 3 to 5% of a voice turn. Making Python twice as fast would save almost nothing.

## Picture: where one voice turn goes

<!-- viz:26-budget -->

```
 customer stops speaking                                              hears the answer
 │■■■■■■ VAD 300│■■■■■ STT 250│■ us 20-60│■■ rerank ≤120│■■■■■■■■ LLM 400│■■■■ TTS 200│■ net 50-80│
 └────────────────────────── about 1.2 to 1.4 seconds ────────────────────────────────┘
```

- **VAD**: notice that the person stopped talking
- **STT**: speech to text · **TTS**: text to speech

## Step by step

**1. Never use only the average.** Nine answers take 1 s, and one takes 11 s. The average is 2 s, which nobody felt.

| Number | Meaning |
|---|---|
| **p50** (median) | Half of the people wait less than this |
| **p95** | 95 of 100 wait less. The slow 5 are here |

**2. Choose a target.** From the SRS:

| ID | What | Target |
|---|---|---|
| NFR-P-01 | First voice sound | 1.5 s p50, 2.5 s p95 |
| NFR-P-02 | First chat word | 1.0 s p50 |
| NFR-P-03 | Our own work | 60 ms p50 |
| NFR-P-04 | Voice from cache or facts | 0.8 s p50 |

**3. Give each step a budget**, like money. If the LLM takes 700 instead of 400, somebody else must save 300, or we need a faster model.

**4. Measure each step inside.** A **trace** is the diary of one request, and each step is a **span**. Kothok sends them to Langfuse *after* the answer: measuring must not slow the customer ([tracing.py](../../../kothok/backend/app/core/tracing.py)).

**5. Separate our time from others' time.** `own time = total − embedding − LLM − rerank`. A real bug (PR 69): waiting for the model was counted as our own time, so our code looked slow.

**6. Warm up, repeat, and write down the conditions.** The first request opens connections and is slower.

## Try it here

<!-- viz:26-percentiles -->

## Real numbers

Kothok on a laptop, 25 questions, **fake** models:

| | p50 | p95 |
|---|---|---|
| Search | 11.2 ms | 15.3 ms |
| All our own work | 11.3 ms | 15.5 ms |

That is well under 60 ms, but be honest: the real local embedding will add 10 to 30 ms.

## In Kothok

[architecture §3 and §8](../../../kothok/docs/02-architecture/architecture.md) · measuring story: [F04 learning note](../../../kothok/docs/11-learning/F04-answer-engine.md)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-26 -->

## Practice: lab `latency`

- 🟢 `percentile` · 🟡 `total_time` · 🔴 `over_budget`

```bash
python3 practice/check.py latency
```

**Measure mini-kothok.** In `red-shop`, add a source with this text, approve it and make the version live. (It has no `:`, so it does not become a fact, and the model must answer.)

```
ঢাকার ভিতরে ডেলিভারি চার্জ ৬০ টাকা।
```

```bash
docker compose exec api python bench.py
```

On our machine: model about **430 ms** p50, cache about **4 ms** p50. Your numbers will differ a little.

**A true story about these numbers.** In step 5 the cache took 0.5 ms. In step 8 a limit of 20 questions per minute was added, and the benchmark then showed a wonderful **0.0 ms**. It was measuring the *error message* "Too many messages". Now `bench.py` stops when an answer has the wrong outcome. The rest of the rise from 0.5 to 4 ms is honest: each question now also reads which version is live. Rule: **always check that you measured the right thing.**

🔴 Change `FAKE_LLM_MS` to 800 and guess both p50 values first. Which one does not change?

## Check yourself

<details><summary>p50 is great, p95 is terrible. What does that suggest?</summary>

Something happens only sometimes: a cache miss, a full connection pool, a busy neighbour on the server, a retry.
</details>

## Summary

Measure before you change. Use p50 and p95, give each step a budget, and look for the biggest block. For Kothok that is the models and the network, not Python.

---

← [25 Agent builder, packs and versions](../part-5-answers/25-agent-builder.md) · [Syllabus](../../SYLLABUS.md) · [27 Parallel work](../part-6-latency/27-parallel.md) →
