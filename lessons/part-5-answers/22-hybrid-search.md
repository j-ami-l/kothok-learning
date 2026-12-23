# Lesson 22: Hybrid search

**Feature:** F4-1, F4-2 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 10: Embeddings and pgvector](../../guides/g10-embeddings-pgvector.md)

## What

**Hybrid search** finds the right chunks in two ways at the same time, and then joins the two lists.

| Way | Good at | Bad at |
|---|---|---|
| **By meaning** (vectors) | "How long to get my parcel?" finds "Delivery takes 2 days" | Exact codes and names |
| **By letters** (trigrams) | "SKU-1250", spelling mistakes | Different words, same meaning |

## Why

The answer can only be as good as the evidence. If search misses the right chunk, no model can save the answer. Bangla makes this harder: `delivery`, `ডেলিভারি` and `delivary` are one thing to a customer.

## Picture

<!-- viz:22 -->

```
            ┌─► by meaning ─► A B C ─┐
 question ──┤                        ├─► RRF joins ─► B A D ─► top 8 chunks
            └─► by letters ─► B D A ─┘
                 (one SQL query, one trip to the database)
```

## Step by step

**1. Embedding.** A small model turns text into a list of numbers (a *vector*). Texts with similar meaning get lists that point in a similar direction. Think of a map where "price" and "cost" are neighbours.

**2. Distance.** *Cosine similarity* measures the angle: 1 is the same direction, 0 is unrelated.

**3. Trigrams.** Cut words into 3-letter pieces: `delivery` → `del eli liv ive ver ery`. A spelling mistake breaks only some pieces.

**4. RRF (Reciprocal Rank Fusion).** The two scores have different units, so you cannot add them. RRF uses only the **place** in each list:

```
 score = 1 / (60 + place in list 1)  +  1 / (60 + place in list 2)

 B: 1/62 + 1/61 = 0.0325    ◄ good in both lists: wins
 A: 1/61 + 1/63 = 0.0323
 D: only list 2: 1/62 = 0.0161
```

**5. Filters inside the search.** Workspace, approved, release. They must be **inside** each list. If you filter afterwards, you may take the best 30 and then throw all 30 away.

**6. Exact or approximate?** An index like HNSW is quick for millions of vectors but can miss some. A small shop has a few hundred chunks. Checking every one takes milliseconds and misses nothing. So Kothok plans exact search up to about 20,000 chunks per workspace.

## Try it here

<!-- viz:22-rrf -->

## An important trap

> RRF tells you the **order**, not if the best one is **good**.

Ask a shop about helicopters. Something is still in place 1, with the score 0.0164. The finished engine therefore also needs the real similarity, with a minimum. In Kothok this is an open task (a `TODO` in `engine.py`, waiting for the benchmark numbers). mini-kothok already does it.

## In Kothok

[retrieval.sql](../../../kothok/backend/app/modules/answer_engine/retrieval.sql): read it top to bottom, four blocks: `vector_ranked`, `trgm_ranked`, `fused`, final `SELECT` · [test_hybrid_search.py](../../../kothok/backend/tests/test_hybrid_search.py) · [ADR-0010](../../../kothok/docs/03-decisions/adr/0010-postgres-pgvector-trgm-exact-search.md)

Query embedding runs **on our own server** with a small model (10 to 30 ms), not over the internet (80 to 200 ms): [ADR-0013](../../../kothok/docs/03-decisions/adr/0013-local-onnx-query-embedding.md).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-22 -->

## Practice: lab `search` and mini step 4

- 🟢 `similarity` · 🟡 `letter_match` · 🔴 `rrf`

```bash
python3 practice/check.py search
```

mini-kothok's embedding is a **toy**: it only sees letters. In the folder `mini-kothok`, while it is running, find the two scores for a Bangla text and an English question:

```bash
docker compose exec api python -c "
from app import text
a, b = text.embed('ডেলিভারি চার্জ ৬০ টাকা'), text.embed('delivery cost?')
print(sum(x * y for x, y in zip(a, b)))"
```

The score is close to 0, though the meaning is the same. That is exactly the job of a real multilingual model.

🔴 In `app/answers.py`, set `MIN_COSINE` and `MIN_LETTERS` to 0 and ask about helicopters. What happens to "not sure"? Undo it.

## Check yourself

<details><summary>Why 60 in the RRF formula?</summary>

It makes the difference between place 1 and 2 small, so being in both lists counts more than being first in one. 60 is the usual value from the original paper.
</details>
<details><summary>Documents and questions must use the same embedding model. Why?</summary>

Each model draws its own map. Coordinates from two different maps cannot be compared.
</details>

## Summary

Search by meaning and by letters, join by place, filter inside. The order alone is not enough: you also need a minimum similarity to be able to say "not sure".

**Go deeper, from zero:** [Guide 10: Embeddings and pgvector](../../guides/g10-embeddings-pgvector.md) · [Guide 11: Search that finds: trigrams, hybrid and reranker](../../guides/g11-hybrid-search.md)

---

← [21 Approval and knowledge releases](../part-4-knowledge/21-approval-releases.md) · [Syllabus](../../SYLLABUS.md) · [23 Grounded answers and "not sure"](../part-5-answers/23-grounded-answers.md) →
