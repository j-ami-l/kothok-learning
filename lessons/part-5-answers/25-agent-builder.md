# Lesson 25: Agent builder, packs and versions

**Feature:** F5 · 🧱 the code is in Kothok today

## What

The **agent builder** makes the agent's settings: name, tone, greeting, languages, rules. Every change is saved as a new **version** that never changes again.

## Why

When a customer complains "your bot said this last Tuesday", you must know exactly which settings and which knowledge were live on Tuesday.

## Picture

<!-- viz:25 -->

```
 approved facts ─┐
 vertical pack ──┼─► version 3 (frozen) ─► tests ─► ready ─► LIVE
 owner's style ──┘                           │
                                             └─► needs_fixes

 version 1: retired     version 2: retired ──restore──► live again in one click
```

## Step by step

**1. The vertical pack.** A bank must never talk about personal balances. An Islamic site must never give a fatwa. The owner cannot forget these rules, because they come with the vertical.

| Pack | Never | Straight to a human | Reviewer needed |
|---|---|---|---|
| E-commerce | Invent stock or discounts | Damaged item, complaint | No |
| Bank | Balance, PIN, investment advice | Lost card, fraud | **Yes** |
| Islamic | Give a ruling of its own | Personal religious question | **Yes** |

Many small rule files on **one** engine. A fourth vertical means a new pack, not a new product.

**2. Honest greeting.** Every greeting must say that the customer is talking to a virtual assistant. Code checks it ([disclosure.py](../../../kothok/backend/app/modules/agents/disclosure.py)).

**3. Immutable versions.** *Immutable* means: cannot be changed. "Edit" really means "make version 4". The database helps: the app role has **no right** to update the settings columns, only the status.

**4. The statuses.**

```
 draft ─► not_ready / needs_fixes ─► ready ─► live ─► retired
                    ▲__ fix = new version       ▲________│ restore
```

**5. Only one live version.** A partial unique index lets the *database* refuse two ([lesson 12](../part-3-backend/12-database-migrations.md)). Publishing changes two rows in one transaction: the old one becomes `retired`, the new one `live`.

**6. Version numbers.** Two people press save together. Both read "last is 3" and both write 4. Kothok takes an **advisory lock**: a lock with a name we choose ("numbers of workspace X"), so they take turns.

**7. Audit log.** Who published, when. It is saved in the *same transaction*: either both happen or neither.

## In Kothok

[verticals/bank.py](../../../kothok/backend/app/verticals/bank.py) · [agents/service.py](../../../kothok/backend/app/modules/agents/service.py): `_make_live` · [migration 0005](../../../kothok/backend/alembic/versions/0005_add_agent_version_audit_log.py) · [test_agents_publish.py](../../../kothok/backend/tests/test_agents_publish.py) · design: [F05](../../../kothok/docs/04-design/F05-agent-builder.md)

Story: the rules existed, but nobody passed them to the engine. All tests of the single parts were green. Only a check of the **whole path** showed it (fixed in PR 88). Now the engine refuses to answer without rules.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-25 -->

## Practice: mini step 6

- 🟢 Read [packs.py](../../mini-kothok/app/packs.py). Log in as `demo-bank`, publish something, and ask: `আমার কার্ড হারিয়ে গেছে`. The model is never asked.
- 🟡 Try to cheat the database as the app role:

```bash
docker compose exec db psql "postgresql://app:app@127.0.0.1/mini" -c "UPDATE agent_version SET release = 9"
```

  Which line in `migrations/0003_fact_release_version.sql` stops you?
- 🔴 Add a fourth vertical, `clinic`: never give a diagnosis, emergencies go to a human, reviewer needed. Which files did you change? Did the engine change?

## Check yourself

<details><summary>Why is "restore" so quick and safe?</summary>

The old version, with its settings and its knowledge release, was never changed. Restore only moves the status "live".
</details>

## Summary

An agent is a frozen version: settings plus rules plus one knowledge release. Packs bring the rules, the database keeps versions honest, and the audit log remembers who did what.

---

← [24 Streaming chat](../part-5-answers/24-streaming-chat.md) · [Syllabus](../../SYLLABUS.md) · [26 Measure first: p50, p95, budgets](../part-6-latency/26-measuring.md) →
