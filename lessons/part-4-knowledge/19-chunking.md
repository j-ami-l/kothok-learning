# Lesson 19: Chunking

**Feature:** F2-5 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 9: RAG from zero](../../guides/g09-rag-zero.md)

## What

**Chunking** cuts long text into small pieces ("chunks"), each about one thing.

## Why

- A model given 80 pages is slow, expensive, and misses details.
- Search works better when one piece has one topic.
- We can show the owner *which* piece an answer came from.

## Picture

<!-- viz:19-chunk -->

```
 # Delivery                        ┌ chunk 1  "Shop info > Delivery"
 Dhaka 60 taka. Outside 120.  ───► │ Dhaka 60 taka. Outside 120.
                                   └
 # Return                          ┌ chunk 2  "Shop info > Return"
 7 days. Bring the receipt.   ───► │ 7 days. Bring the receipt.
                                   └
 Bad cut:  "...Dhaka 60 taka. Outside" | "120. # Return 7 days..."
```

## Step by step

**1. Cut where the writer cut.** Headings, list items, table rows. Never mix two sections.

**2. Size.** Kothok: at most **1200** characters, at least **80**.

| Too big | Too small |
|---|---|
| Many topics, weak match, more tokens | "120 taka." For what? |

**3. If a section is too long, cut at sentences.** In Bangla a sentence ends with `।`. But a dot is not always an end: `Tk. 60` and `10.5` must stay together.

**4. Carry the context.** Put the document title and heading path into each chunk. A chunk "7 days." alone is useless; "Return policy: 7 days." is good.

**5. Tables and CSV need care.** A row `Blue saree, 1250, 12` means nothing without its header. So each row becomes: `name: Blue saree, price: 1250, stock: 12`.

**6. Remember the origin.** Each chunk stores its source, page and position. "Where did you read that?" always has an answer.

## In Kothok

[chunker.py](../../../kothok/backend/app/modules/sources/chunker.py): `chunk_text`, `_split_sentences`, `_parse_csv_chunks`, `_with_doc_title`. The tests are a good list of strange cases: [test_sources_chunker.py](../../../kothok/backend/tests/test_sources_chunker.py).

A small version: `chunk()` in mini-kothok's [text.py](../../mini-kothok/app/text.py).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-19 -->

## Practice: lab `chunking`

- 🟢 `sentences` · 🟡 `pack` · 🔴 `chunk_page`

```bash
python3 practice/check.py chunking
```

🔴 In mini-kothok, change `max_chars` from 400 to 40 in `app/text.py`. Add a source with four sentences, approve it, and ask questions. Which answers became worse? Undo with `git restore app/text.py`.

## Check yourself

<details><summary>Some systems let neighbouring chunks overlap by 100 characters. What is good and bad about it?</summary>

Good: a fact on the border appears whole in one of them. Bad: more rows, and the same text can fill two of the best eight places. Cutting by structure needs overlap less.
</details>

## Summary

One chunk, one topic, with its title and origin. Cut at headings first, at sentences second, and never inside a number, a table row or a word.

**Go deeper, from zero:** [Guide 9: RAG from zero](../../guides/g09-rag-zero.md)

---

← [18 The crawler and the SSRF guard](../part-4-knowledge/18-crawler.md) · [Syllabus](../../SYLLABUS.md) · [20 Facts: extract, missing, conflicting](../part-4-knowledge/20-facts.md) →
