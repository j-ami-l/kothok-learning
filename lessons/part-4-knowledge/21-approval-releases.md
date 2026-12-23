# Lesson 21: Approval and knowledge releases

**Feature:** F3-4 to F3-6 · 📐 taught from the design

## What

Nothing reaches a customer before a person approves it. Approved knowledge is saved in numbered sets called **knowledge releases**.

## Why

Think about this:

```
 Monday    agent tested with "60 taka"   score 96   live
 Tuesday   owner approves "70 taka"
 Question: what does the live agent say on Tuesday?
```

If it says 70 at once, customers get something that was **never tested**. Maybe the new text broke another answer. The score 96 is now a lie.

> **The tested knowledge must be exactly the live knowledge.**

## Picture

<!-- viz:21 -->

```
 release:          1        2        3        4
 fee = 60          ├────────┤                         from 1, to 3
 fee = 70                            ├──────────►     from 3, no end
 return = 7 days   ├────────────────────────────►     from 1, no end

 agent v1 (live)      reads release 2  ─► 60
 agent v2 (testing)   reads release 3  ─► 70
```

## Step by step

**1. Status.** Each chunk and fact is `pending`, `approved` or `rejected`. Search uses only approved ones. We save who approved, and when.

**2. A release is just a number** per workspace. It goes up when changes are approved.

**3. Never change a value in place.** End the old row and add a new one. One rule decides if a row is valid in release R:

```sql
release_from <= R AND (release_to IS NULL OR release_to > R)
```

Test yourself: a row "from 1, to 3" is valid in 1 and 2, **not** in 3.

**4. Each agent version is tied to one release** ([lesson 25](../part-5-answers/25-agent-builder.md)). Publishing a version changes the knowledge too. Going back to an old version brings the old knowledge back.

**5. Deleting is different.** If the owner deletes a source, it disappears from **all** releases at once, live too. Maybe it was private. The agent then says "not sure" until a new version is ready.

## Try it here

<!-- viz:21-releases -->

## Why not copy everything for each version?

Simple, but one changed word would copy and re-index thousands of chunks. Two numbers per row cost almost nothing ([ADR-0026](../../../kothok/docs/03-decisions/adr/0026-versioned-approved-knowledge.md)). The price: every query needs the filter, and a corrected price reaches customers only after the retest.

## In Kothok

- The filter is already in [retrieval.sql](../../../kothok/backend/app/modules/answer_engine/retrieval.sql).
- The columns are in the [chunk migration](../../../kothok/backend/alembic/versions/0004_add_knowledge_chunk_table.py).
- F3 connects the approval screens and the real release number (until then a stub returns `1`).

In mini-kothok, `approve()` in [knowledge.py](../../mini-kothok/app/knowledge.py) does all of it in one transaction: raise the release, end old rows, start new rows, create a version.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-21 -->

## Practice: lab `releases` and mini step 6

- 🟢 `valid_in` · 🟡 `knowledge` · 🔴 `approve_change`

```bash
python3 practice/check.py releases
```

See the rows in mini-kothok:

```bash
docker compose exec db psql -U admin mini -c "SELECT name, value, review_status, release_from, release_to FROM fact ORDER BY name, release_from"
```

🔴 Two people approve different sources in the same moment. Which line in `approve()` makes them take turns? What could go wrong without it?

<details><summary>Answer</summary>

The `UPDATE workspace SET release = release + 1` comes first. It locks the row, so the second approval waits. Without it, both could get the same release number, or both could miss each other's conflicting fact.
</details>

## Check yourself

<details><summary>Why must the cache key contain the release number?</summary>

Otherwise version 2 could give an answer that was saved by version 1: the old price.
</details>

## Summary

People approve, releases number the approved state, and rows say from when to when they are valid. So a tested version always answers from exactly the knowledge it was tested with.

---

← [20 Facts: extract, missing, conflicting](../part-4-knowledge/20-facts.md) · [Syllabus](../../SYLLABUS.md) · [22 Hybrid search](../part-5-answers/22-hybrid-search.md) →
