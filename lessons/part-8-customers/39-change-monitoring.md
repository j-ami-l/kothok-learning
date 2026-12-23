# Lesson 39: Change monitoring and retesting

**Feature:** F12 · 📐 taught from the design

## What

The shop changes its website. Kothok notices, shows the difference, waits for a yes, tests again, and only then goes live.

## Why

A perfect agent becomes wrong by itself when the world changes. Most chatbots are right on day 1 and nobody checks on day 30. **"Verified" must stay true.**

## Picture

<!-- viz:39 -->

```
 re-crawl ─► hash same? ─ yes ─► stop (nothing to do)
                │ no
                ▼
        read, chunk, find facts (pending)
                ▼
        diff:  delivery  60 ─► 70        live agent still says 60,
                ▼                        with its own old release
        owner approves ─► release 8
                ▼
        candidate version 5 ─► test run ─► needs fixes? repair
                ▼ ready
        owner publishes ─► live says 70
```

## Step by step

**1. Find changed pages cheaply.** Compare the hash of the clean text with the old one. 98 of 100 pages are the same: skip them. Hash the *main text*, not the HTML, because HTML changes with every visit (a clock, an advert).

**2. Show facts, not text.** A comparison of 3 pages of text helps nobody. "Delivery charge: **60 → 70**, source: Delivery page" does. Three kinds: changed, new, gone.

**3. A person approves.** A price "0 taka" may be a mistake on the website, or a hacked page.

**4. A new release and a candidate version.** Same settings, new knowledge.

**5. Run the tests again.** Why everything, if only one fact changed? Because a new chunk can change the search results of *other* questions.

**6. The old version stays live** the whole time, complete with its old knowledge. Customers get 60 until the owner publishes. A slightly old, tested answer is better than a new, untested one.

**7. Alarm** if the score falls or a critical scenario fails.

**8. Be idempotent.** The re-crawl job may run twice. Same hashes, so the second one does nothing.

## Everything comes together here

F2 (crawl, hash) · F3 (diff, approve, release) · F5 (version) · F6 and F7 (tests, gates) · F4 (release in search and cache). If you can explain this picture, you understand Kothok.

## In Kothok

Tasks F12-1, F12-2; FR-12.01 to FR-12.07 in the [SRS](../../../kothok/docs/01-requirements/srs.md); [ADR-0026](../../../kothok/docs/03-decisions/adr/0026-versioned-approved-knowledge.md). First version: a "check now" button. Later: automatic, by plan.

In mini-kothok, `PUT /sources/{id}` plays the re-crawl: `recheck_source` in [main.py](../../mini-kothok/app/main.py).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-39 -->

## Practice: lab `changes` and mini step 9

- 🟢 `page_changed` · 🟡 `fact_diff` · 🔴 `next_step`

```bash
python3 practice/check.py changes
```

🟡 Play the whole circle in mini-kothok's browser console (red-shop):

```js
const j = (m, u, b) => fetch(u, {method: m, headers: {"content-type": "application/json"}, body: b && JSON.stringify(b)}).then(r => r.json());
const s = await j("POST", "/sources", {title: "Eid", body: "Eid gift box: 500 taka"});
await j("PUT", `/sources/${s.id}`, {title: "Eid", body: "Eid gift box: 500 taka"});   // changed: false
```

Approve it and make it live. Then `PUT` again with `550 taka`, and read "Changed" in the Review list. Ask `Eid gift box?` before and after publishing. At last, go back to the old version and ask again.

🔴 A page disappears (404) in the re-crawl. Should its facts be deleted at once? Think of a website that is down for ten minutes.

## Check yourself

<details><summary>The owner says: "The price changed, I want it live now, without tests." What do you answer?</summary>

The tests take minutes and protect against new mistakes. If the old answer does harm now, the owner can delete the source: that works at once in every version, and the agent says "not sure" until the new version is ready.
</details>

## Summary

Hash to notice, diff to show, approve to accept, test to prove, publish to change. Until the last step, customers keep the old, tested version.

---

← [38 Conversations and human handoff](../part-8-customers/38-conversations-handoff.md) · [Syllabus](../../SYLLABUS.md) · [40 Tests and CI](../part-9-ship/40-tests-ci.md) →
