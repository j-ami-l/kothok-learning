# Guide 10: Embeddings and pgvector

**For:** you read guide 9 · **Kind:** measured on this laptop, 2026-12-23 · **Practice:** lab `search`, the database experiment

## What

An **embedding** is a list of numbers that describes the **meaning** of a text. **pgvector** is an extension that lets PostgreSQL store these lists and find the nearest ones.

## Why

"How long until my parcel comes?" and "Delivery takes 2 days" have no important word in common. A search by letters finds nothing. On a map of meaning they are neighbours.

## Picture

<!-- viz:g10-map -->

## Level 1: zero

**1. A map with only two numbers.** Imagine each text gets two numbers: "how much is it about money?" and "how much about time?".

```
 "delivery cost"      [0.9, 0.1]
 "price of shipping"  [0.8, 0.2]     ◄ near the first one
 "opening hours"      [0.1, 0.9]     ◄ far away
```

Real models use 384, 768 or more numbers, and nobody chose their meaning. The model learned them from many millions of texts.

**2. Near means: the same direction.** *Cosine similarity* compares directions. 1 is the same direction, 0 has nothing in common, -1 is the opposite direction.

```python
def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (length(a) * length(b))
```

**3. In SQL.** `<=>` is the cosine **distance**, that is 1 minus the similarity. 0 is the same, 1 has nothing in common, 2 is the opposite. Small is good:

```sql
SELECT content FROM knowledge_chunk
ORDER BY embedding <=> '[0.12, -0.03, ...]'
LIMIT 8;
```

## Level 2: medium

**4. The same model on both sides.** Chunks are embedded once, when they are saved. The question is embedded each time. Both must use the same model, because each model draws its own map. If you change the model, you must embed **all** chunks again. So save the model's name and version with every vector.

**5. Where does the model run?** For chunks, time is not important: the worker does it in groups. For questions, every millisecond counts. Kothok plans a small model on its own processor with ONNX: 10 to 30 ms, instead of 80 to 200 ms over the internet ([ADR-0013](../../kothok/docs/03-decisions/adr/0013-local-onnx-query-embedding.md)).

**6. Bangla decides which model.** Many models are good in English and weak in Bangla or Banglish ("delivery charge koto?"). You cannot see this on the model's website. So Kothok tests models with its own Bangla questions ([lesson 29](../lessons/part-7-verification/29-benchmark.md)). Until this choice is made, the column has no fixed size, and the tests use a fake embedder.

**7. Exact search looks at every chunk.** It never misses. Is it slow? Measured, with 128 numbers per vector:

| Chunks | Exact search |
|---|---|
| One shop, 500 to 2000 chunks | 1 to 3 ms |
| All 10,000 | 1.7 ms |
| All 40,000 | 10 ms |

Why are 10,000 chunks not slower than one shop's 500? Because all these times are tiny. The rows of one shop lie scattered over the whole table and must be collected first, while reading a small table from start to end is very cheap. Do not compare 1 ms with 3 ms: such small numbers change from run to run. Look at the big step: 40,000 chunks need about six times as long as 10,000.

A shop has a few hundred chunks. So exact search is enough, and Kothok plans it up to about 20,000 chunks per workspace ([ADR-0010](../../kothok/docs/03-decisions/adr/0010-postgres-pgvector-trgm-exact-search.md)).

## Level 3: deep

**8. HNSW: quick, but not exact.** It is a network of roads between neighbours, with motorways on top. You start on the motorway, get off near the goal, and take small streets at the end. You do not look at everything, so you can miss a neighbour.

| 40,000 vectors | Time | True neighbours found |
|---|---|---|
| Exact | 10 ms | 100 of 100 |
| HNSW, normal settings | 0.8 ms | 31 of 100 |

**Be careful with this 31.** My vectors were random numbers. Random points have no groups, and that is the hardest case for HNSW. Real texts form groups, and the result is usually much better. But the lesson stays: **measure the hits, not only the time.** `hnsw.ef_search` looks further: more hits, more time.

**9. The filter trap.** HNSW finds the nearest 40 of **all** shops. Then the database throws away the other shops:

| Search | Rows, when we asked for 10 |
|---|---|
| HNSW, then filter by shop | **1.6** |
| The same with `hnsw.iterative_scan = relaxed_order` | 10 |

No error, no warning, only a worse answer. Kothok's [retrieval.py](../../kothok/backend/app/modules/answer_engine/retrieval.py) already sets the iterative scan. Row-Level Security is such a filter too.

**10. Space.** One number needs 4 bytes. 768 numbers are about 3 KB for each chunk, often more than the text itself. 20,000 chunks are about 60 MB, plus the index. `halfvec` uses 2 bytes per number and halves this, with a very small loss.

**11. What an embedding does not know.** "We deliver on Friday" and "We do **not** deliver on Friday" are close neighbours: nearly the same topic. "60 taka" and "70 taka" too. Search finds the **topic**. The exact truth must come from the text or from approved facts.

**12. Give each chunk its context.** "It costs 60 taka." What does? Kothok keeps the heading (`heading_path`) next to the chunk. If the heading is part of the embedded text, the vector knows the topic.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g10 -->

## Practice

- 🟢 Lab `search`, first task: write `similarity` yourself.

```bash
python3 practice/check.py search
```

- 🟡 Start `lab-db` (`experiments/README.md`), then `docker exec -it lab-db psql -U postgres`. Type `CREATE EXTENSION IF NOT EXISTS vector;` and then `SELECT '[1,0]'::vector <=> '[1,1]'::vector;`. Try other pairs. When is the result 0, 1 and 2?
- 🔴 Add a line `SET hnsw.ef_search = 200` before the HNSW measurement in `experiments/database/measure.py`. How do hits and time change?

## Check yourself

<details><summary>Why did exact search win in Kothok, although HNSW is quicker?</summary>

A workspace has few chunks, so exact needs only a few ms. The model needs 400 ms. Saving 2 ms is not worth a missed price.
</details>
<details><summary>A new embedding model is better. Can you use it only for new chunks?</summary>

No. Old and new vectors come from different maps. You need to embed everything again, then switch at once.
</details>

## Summary

Embeddings turn meaning into places on a map. Near means a similar topic, not the same truth. For small shops, exact search is quick enough. If you use HNSW, count what it misses.
