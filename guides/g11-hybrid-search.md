# Guide 11: Search that finds: trigrams, hybrid and reranker

**For:** you read guides 9 and 10 · **Practice:** lab `search`, mini-kothok

## What

Search by meaning alone is not enough. This guide adds **search by letters**, joins both lists (**hybrid search**), and then puts the best ones in a better order (**reranker**).

## Why

Vectors are bad at exact things: "SKU-1250", a person's name, "bKash". Letters are bad at other words with the same meaning. Each one covers the other's weakness.

## Picture

<!-- viz:22 -->

## Level 1: zero

**1. Trigrams are pieces of three letters.** PostgreSQL's `pg_trgm` cuts every word, with spaces at the edges:

```
 delivery  →  "  d" " de" del eli liv ive ver ery "ry "
 delivary  →  "  d" " de" del eli liv iva var ary "ry "
 common: 6 of 12 different pieces  →  similarity 0.5
```

One wrong letter breaks only three pieces. So spelling mistakes are still found.

**2. Two questions to the database.**

| Function | Asks | Good when |
|---|---|---|
| `similarity(a, b)` | Are both texts alike as a whole? | Both are short |
| `word_similarity(question, text)` | Is the question alike to **some part** of the text? | Short question, long chunk |

Kothok takes the larger of the two.

**3. An index for letters.** A **GIN** index is like the word list at the end of a book: for every piece it knows the rows. It is used by the operators `%` and `<%` in the `WHERE` part.

## Level 2: medium

**4. Join by place: RRF.** Cosine says 0.83, trigram says 0.41. You cannot add them, the units are different. So use only the place:

```
 score = 1 / (60 + place by meaning) + 1 / (60 + place by letters)
```

Try it here. Move chunks up and down:

<!-- viz:22-rrf -->

**5. One query, four blocks.** Open [retrieval.sql](../../kothok/backend/app/modules/answer_engine/retrieval.sql):

| Block | Does |
|---|---|
| `vector_ranked` | best 30 by meaning |
| `trgm_ranked` | best 30 by letters |
| `fused` | `FULL OUTER JOIN`: keep chunks that are in only one list, add the RRF points |
| last `SELECT` | get the texts of the best 8 |

It is one trip to the database, not three.

**6. Filter inside, not afterwards.** Workspace, `approved` and release stand inside **both** lists. If you took the best 30 first and filtered then, nothing might be left.

## Level 3: deep

**7. The reranker reads both texts together.** An embedding looks at question and chunk **separately**. A reranker (a *cross-encoder*) reads the pair at once and gives one score. It is much more exact, and much slower. So it looks at 10 chunks at most. Kothok's search gives it 8.

```
 20,000 chunks ─► search: quick and rough ─► the best 8 ─► reranker: slow and exact ─► the right order
```

**8. A reranker with a stopwatch.** [rerank.py](../../kothok/backend/app/modules/answer_engine/rerank.py) has four ways out:

| Case | What happens |
|---|---|
| Only one chunk | Skip |
| Clear winner (first ≥ 1.5 × second) | Skip |
| Not finished after 120 ms | Use the old order |
| Error | Use the old order |

The customer never waits longer because of a small improvement.

**9. What does "clear winner" mean with RRF?** Calculate it. First in both lists: 2/61 = 0.0328. Second in both lists: 2/62 = 0.0323. That is only 1.02 times more. The ratio 1.5 is reached only when the first chunk is in **both** lists and the second in only **one** (0.0328 against about 0.016). So in truth the rule says: "both searches agree on this one, and on no other". Always calculate what a limit really means.

**10. RRF knows the order, not the quality.** The best chunk for "helicopter" also gets place 1. So RRF cannot decide when to say "not sure". For that you need the real similarity with a minimum. In Kothok this is an open `TODO` in [engine.py](../../kothok/backend/app/modules/answer_engine/engine.py), and [guide 13](g13-rag-quality.md) shows how to choose the number.

**11. Bangla needs help from both sides.** NFC makes equal letters equal ([lesson 17](../lessons/part-4-knowledge/17-parsing-bangla.md)). The word list (`vocabulary_term`) keeps other spellings of one word. Trigrams find typing mistakes. Vectors join "ডেলিভারি" and "delivery", if the model is good.

**12. Other ways you will hear about.**

| Name | Idea | Why not now |
|---|---|---|
| BM25 | Rare words count more | Needs another extension or system; trigrams handle mistakes better |
| Query rewriting | A model makes the question clearer first | One more model call, about 400 ms |
| HyDE | Let the model invent an answer, and search with it | Slow, and strange for a system that must not invent |

Each could help. Each must first win in the benchmark.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g11 -->

## Practice

- 🟢 Lab `search`, second task: letters. 🔴 third task: RRF.

```bash
python3 practice/check.py search
```

- 🟡 In `lab-db` (start it as in `experiments/README.md`): `CREATE EXTENSION IF NOT EXISTS pg_trgm; SELECT similarity('delivery', 'delivary'), show_trgm('delivery');`
- 🔴 In mini-kothok, find one question that only the letters answer, and one that only the meaning would answer.

## Check yourself

<details><summary>Why not let the reranker read all chunks?</summary>

It must read each pair with a model. 500 pairs would take seconds.
</details>
<details><summary>A chunk is only in the list by letters. Can it win?</summary>

It can come into the best 8, but a chunk that is high in both lists gets about twice as many points.
</details>

## Summary

Letters and meaning cover each other's weakness. RRF joins them by place. A reranker improves the order, under a time limit. And the order never tells you if the best one is good enough.
