# Lesson 38: Conversations and human handoff

**Feature:** F10 · 📐 taught from the design

## What

After the answer, three things remain: **save** the conversation, **call a human** when needed, and **collect** what the agent did not know.

## Why

```
 "I'm not sure" ─► saved as an unanswered question ─► owner writes the answer
        ▲                                                       │
        └──────── next customer gets a real answer ◄── approved fact
```

This circle makes the agent better every week, without training a model.

## Picture

<!-- viz:38 -->

```
 question ─► answer ─► customer                       (nobody waits for saving)
                 └───► message row: text, outcome, sources, channel, language
                              │
        ┌─────────────────────┼───────────────────────┐
        ▼                     ▼                       ▼
   transcripts        handoff ticket            unanswered list
                      open ► in progress ► closed
                      + email to staff
```

## Step by step

**1. Save after answering.** Writing to the database takes milliseconds, but why should the customer wait for them? Stream first, then save.

**2. Outcome** for each message: `grounded`, `fact_hit`, `cache_hit`, `not_sure`, `handoff`. This one word feeds all statistics.

**3. When to call a human:**

| Trigger | Example |
|---|---|
| The customer asks | "মানুষের সাথে কথা বলতে চাই" |
| Sensitive topic from the pack | Lost card, fatwa |
| "Not sure" again and again | Two in a row |
| Frustration | "This is useless!!" |

The first two need no model: a rule is quick and safe.

**4. Collect only what is needed**: name, phone, problem. Then make a **ticket** and send an email. The customer hears an honest sentence: "somebody will contact you", never "your problem is solved".

**5. A ticket is a state machine** too: `open → in progress → closed`, and `closed → open` if the customer comes back. Without rules, two staff members work on the same ticket, or a ticket closes that nobody touched.

**6. If the email fails**, the ticket must still exist. So: save the ticket first, then send the email with a retrying job.

**7. Unanswered questions.** Group equal ones and show the most frequent first. The owner writes an answer, and it becomes a **pending** fact, with the normal approval, release and tests. No shortcut into the live agent.

**8. Privacy.** Transcripts contain names and phone numbers. RLS, no personal data in logs, and deletion after a time.

## In Kothok

Tasks F10-1 to F10-3; FR-10.01 to FR-10.07 in the [SRS](../../../kothok/docs/01-requirements/srs.md). The chat socket that will save messages: [ws.py](../../../kothok/backend/app/modules/conversations/ws.py).

In mini-kothok: `serve` in [chat.py](../../mini-kothok/app/chat.py), and `inbox` in [main.py](../../mini-kothok/app/main.py).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-38 -->

## Practice: lab `handoff` and mini step 8

- 🟢 `needs_handoff` · 🟡 `move_ticket` · 🔴 `top_unanswered`

```bash
python3 practice/check.py handoff
```

- 🟢 In the demo widget, ask two things the shop does not know. The contact form appears. Fill it with an invented name, and then open <http://localhost:8100/inbox>.
- 🔴 Add `POST /handoffs/{id}/status` to mini-kothok with your `move_ticket` rule. Two staff members click "in progress" in the same second. How can the *database* let only one win?

<details><summary>Hint</summary>

`UPDATE handoff SET status = 'in_progress' WHERE id = $1 AND status = 'open' RETURNING id`. The second one finds no row.
</details>

## Check yourself

<details><summary>Why do test chats not appear in the inbox?</summary>

They have the channel `test`. Otherwise the test suite's trick questions would be the "most frequent customer questions".
</details>

## Summary

Answer first, save second. Rules decide when a human is needed, a ticket makes sure nobody is forgotten, and unanswered questions become tomorrow's facts.

---

← [37 Voice turns, interruptions, tokens](../part-8-customers/37-voice-turns.md) · [Syllabus](../../SYLLABUS.md) · [39 Change monitoring and retesting](../part-8-customers/39-change-monitoring.md) →
