# Lesson 28: Cache, fact lookup, reranker

**Feature:** F4-5, F4-6 · 🧱 the code is in Kothok today

## What

Three tools that make answers faster or better:

| Tool | Does | Saves |
|---|---|---|
| **Cache** | Remembers an answer | The whole model call |
| **Fact lookup** | Reads an exact fact | The whole model call |
| **Reranker** | Sorts the chunks better | Nothing: it costs up to 120 ms, but improves the answer |

## Why

Skipping the model saves about 600 ms in voice (model plus part of the waiting). Customers ask the same 20 questions again and again.

## Picture

<!-- viz:28 -->

```
 question ─► exact cache ─► fact lookup ─► semantic cache ─► search ─► rerank? ─► LLM
              ~1 ms           ~5 ms          ~5 ms           10-20 ms    ≤120 ms    400 ms
              same words      price, hours   same meaning                skip if a
                                             (≥ 0.92)                    clear winner
```

## Step by step: the cache

**The key decides everything.**

```
 kothok:ans:{workspace}:{release}:{hash of the clean question}
              │             │
              │             └─ new knowledge ─► new key ─► no old price
              └─ another shop ─► another key ─► no leak
```

*"There are only two hard things: naming things and cache invalidation."* The release number in the key solves most of the second one: old entries are simply never asked for again.

**Semantic cache.** "Delivery charge?" and "Delivery cost?" mean the same. Compare vectors, and accept from 0.92. Too low is dangerous: "charge **inside** Dhaka" and "charge **outside** Dhaka" are very similar sentences with different answers.

**Follow-up questions skip the cache.** "And outside?" means nothing without the chat before it.

## Try it here

<!-- viz:28-cache -->

## Step by step: fact lookup

Find the intent (delivery charge), the place (inside or outside), and read one approved row.

**The bug that teaches it (issue 74).** The question was `Dhaka baire delivery charge` (outside Dhaka). The lookup saw "Dhaka" and "delivery charge", and answered **60**, the price for *inside*. A quick, confident, wrong answer.

The fix: words like `baire` / `বাইরে` exclude the "inside" fact. And the rule: **if there is any doubt, return nothing** and let search and the model do it. A shortcut may be missing, but never wrong.

## Step by step: reranker

Search is quick but rough. A reranker reads question and chunk *together* and gives a better order. It is slow, so:

1. **Skip** when the best chunk is clearly best (1.5 times the second).
2. **Time limit** of 120 ms. If it is late, use the old order.

```python
try:
    return await asyncio.wait_for(rerank(...), timeout=0.120)
except TimeoutError:
    return original_order
```

This pattern is called *graceful degradation*: a bit worse is better than late ([ADR-0012](../../../kothok/docs/03-decisions/adr/0012-reranker-with-skip-and-timeout.md)).

## In Kothok

[cache.py](../../../kothok/backend/app/modules/answer_engine/cache.py) · [facts_lookup.py](../../../kothok/backend/app/modules/answer_engine/facts_lookup.py) · [rerank.py](../../../kothok/backend/app/modules/answer_engine/rerank.py) · [test_cache_and_fact_lookup.py](../../../kothok/backend/tests/test_cache_and_fact_lookup.py)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-28 -->

## Practice: lab `cache` and mini step 5

- 🟢 `cache_key` · 🟡 `fact_answer` · 🔴 `clear_winner`

```bash
python3 practice/check.py cache
```

- 🟡 In mini-kothok, ask the same question twice with `ask.py`. Compare `grounded` and `cache_hit`. Look at the keys: `docker compose exec redis redis-cli --scan --pattern 'mini:ans:*'`
- 🔴 Remove `{release}` from `key()` in [cache.py](../../mini-kothok/app/cache.py). Change a price, publish, and ask. Did you get the old price? Undo it.

## Check yourself

<details><summary>Why cache only answers that finished completely?</summary>

If the customer leaves in the middle, half a sentence would be saved and given to everyone for an hour.
</details>

## Summary

Cache by workspace and release. Fact lookup must be exact or silent. The reranker helps only if it is on time. Fast is good, but fast and wrong is the worst result.

**Go deeper, from zero:** [Guide 8: Redis and arq, zero to deep](../../guides/g08-redis-arq.md)

---

← [27 Parallel work](../part-6-latency/27-parallel.md) · [Syllabus](../../SYLLABUS.md) · [29 The Bangla benchmark: choosing models](../part-7-verification/29-benchmark.md) →
