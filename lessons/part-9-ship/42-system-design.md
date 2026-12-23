# Lesson 42: System design, all together

**Feature:** all · 📐 taught from the design

## What

**System design** means: choose the parts, connect them, and know *why*, and what each choice costs.

You have already touched every part. Now see it whole.

## Picture: the complete Kothok

<!-- viz:42 -->

```
  OWNER                                        CUSTOMER on shop.example
    │                                              │              │
    ▼                                              ▼ chat         ▼ voice (UDP)
 ┌──────────── Vercel ────────────┐                │              │
 │ dashboard (Next.js)  agent.js  │                │              │
 └────┬───────────────────────────┘                │              │
      │ REST                                       │ WebSocket    │ WebRTC
 ═════▼════════════ one VPS in Singapore ══════════▼══════════════▼═════════
 ║  Caddy (HTTPS) ───────────────► api        livekit ◄──► voice-agent    ║
 ║                                  │ │                        │           ║
 ║             ┌── jobs ── Redis ◄──┘ │   (same Answer Engine) │           ║
 ║             ▼             ▲        ▼                        ▼           ║
 ║          worker ──────────┴──► PostgreSQL + pgvector ◄──────┘           ║
 ║          scheduler             SeaweedFS (files)                        ║
 ═══════════╪════════════════════════╪══════════════════════════════════════
            ▼                        ▼
     hosted AI: LLM, grader,    backups outside the server
     STT, TTS, Langfuse
```

## Step by step: seven choices and their price

| Choice | We get | We pay |
|---|---|---|
| **Modular monolith** | One repo, one deploy, no network inside | Discipline, to keep the rooms separate |
| **One Postgres for all** | One backup, one isolation system | Not the fastest for huge vector sets |
| **Four process types** | Tests cannot slow down calls | More containers |
| **One server near users** | Short ways, low price | If it dies, everything is down |
| **Hosted models** | Good Bangla, no graphics card | Cost, limits, dependence |
| **Knowledge releases** | Tested = live | Changes reach customers later |
| **Same engine for chat, voice, tests** | Tests prove the real thing | The engine must suit all three |

There is no perfect design. A good designer can say the right column aloud.

## Rules that come back everywhere

1. **Fail closed.** No workspace, no rows. No rules, no answer. No live version, no reply.
2. **Models suggest, code decides.**
3. **Slow work goes to the queue.**
4. **Every shortcut may fail quietly** (cache, reranker) but never give a wrong answer.
5. **Never change history**: versions, releases, migrations, the audit log.

## What if it grows?

| Problem | First step |
|---|---|
| Chat is slow at busy hours | More `api` copies behind Caddy (they keep no state) |
| Test runs block uploads | Separate workers per queue |
| Database is the limit | Bigger machine, then a read copy |
| One bank has 1 million chunks | HNSW index for that workspace |
| The server dies | Move the database to a managed service, two servers |

Notice the word *first*. Building for a million users today costs time that three students do not have.

## What if a part dies?

| Dead part | Customer sees | Good? |
|---|---|---|
| Redis | Chat without cache; no new jobs, no rate limits | Mostly |
| LLM provider | Second provider, or a polite handoff | Yes |
| Langfuse | Nothing | Yes |
| Worker | Chat works, uploads wait | Yes |
| PostgreSQL | Nothing works | No: so back it up |

## In Kothok

[architecture.md](../../../kothok/docs/02-architecture/architecture.md) (now you can read all of it) · [all decisions in easy words](../../reference/decisions.md)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-42 -->

## Practice

- 🟢 Draw the picture from memory. Mark with a colour: which boxes does one chat question touch?
- 🟡 Do the "dead part" table in reality with mini-kothok: stop `worker`, then `redis`, then `db`, one at a time. (After Redis comes back, also run `docker compose restart worker`.) Compare with the table. Where is mini-kothok weaker than the design?
- 🔴 A teacher asks: "Why not microservices?" and "Why not Qdrant?" and "Why not Python threads?" Answer each in two sentences, with one honest disadvantage of our choice.

## Check yourself

<details><summary>Why may api have many copies, but the scheduler only one?</summary>

api keeps no state; every request brings everything it needs. Two schedulers would start each nightly backup twice.
</details>

## Summary

One package, four programs, one database, one server, hosted models. Each choice has a reason and a price. Knowing the price is what makes it *design*.

---

← [41 Security as one picture](../part-9-ship/41-security.md) · [Syllabus](../../SYLLABUS.md) · [43 Deployment: VPS, HTTPS, Vercel](../part-9-ship/43-deployment.md) →
