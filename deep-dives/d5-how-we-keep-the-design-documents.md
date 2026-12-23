# Deep dive 5: How we keep the design documents

**Kind:** from the real `kothok/docs` folder

## What

Kothok has a folder `docs/` with everything that was decided *before* and *while* writing code. It is kept in Git and reviewed like code. This is called **docs as code**.

## Why

- Three people must build the **same** product.
- In three months nobody remembers *why* something was chosen.
- An AI assistant reads the same rules as a teammate.

## Picture

<!-- viz:d5-docs -->

## Step by step: what each document answers

| Document | Question it answers | Example |
|---|---|---|
| Blueprint | What do we dream of, and for whom? | "Owners approve every fact" |
| **SRS** (requirements) | What **shall** the system do? | FR-4.07: say "not sure" and offer a human |
| **Architecture** | Which parts, and how do they talk? | One backend, separate worker |
| **ADR** (decision) | Why this and not that? | ADR-0010: PostgreSQL for search, no extra database |
| **Design doc** (one per feature) | How exactly do we build F2? | Tables, addresses, failures |
| Task list | Who does what, in which order? | F4-3 waits for F4-2 |
| **Traceability** | Where is FR-4.07 built and tested? | requirement → code → test |
| Risk register | What can go wrong? | R-16: arq gets no new features |
| Learning notes | What did we learn while building? | F04-answer-engine.md |

## Who wins when two documents disagree?

```
 1 accepted ADR   ◄ strongest
 2 SRS
 3 architecture.md
 4 feature design doc
 5 code
 6 blueprint, feature plan
```

Repair the **lower** one, in a pull request. Never leave the conflict there. (Today the ADRs are still "proposed", so the SRS is on top until the team accepts them.)

## The life of one decision (ADR)

<!-- viz:d5-adr -->

An accepted ADR is **never edited**. If you change your mind, you write a new one that says "replaces ADR-0010". So the history stays honest: you can still read what you believed before.

## The life of one requirement

<!-- viz:d5-trace -->

The rule: update the row in the traceability table **in the same pull request** as the code. If you do it "later", it never happens.

## The writing rules

1. **"shall", one thing, testable.** "The chat is fast" cannot be tested. "First word within 1.0 s (p50)" can.
2. **Numbers over adjectives.**
3. **IDs are never used again.** A deleted requirement keeps its number.
4. **Diagrams are text** (Mermaid), so Git can show what changed.
5. **Link, don't copy.** Two copies will disagree one day.
6. **The design doc says what exists**, not what was once planned.

## In Kothok

- The map of all documents: [docs/README.md](../../kothok/docs/README.md)
- The writing rules: [CONVENTIONS.md](../../kothok/docs/CONVENTIONS.md)
- Templates: [adr.md](../../kothok/docs/templates/adr.md) and [design-doc.md](../../kothok/docs/templates/design-doc.md)
- A real decision to read: [ADR-0010](../../kothok/docs/03-decisions/adr/0010-postgres-pgvector-trgm-exact-search.md)
- The matrix: [traceability.md](../../kothok/docs/traceability.md)

## Practice

- 🟢 Open the traceability matrix and find FR-2.04. Which files build it? Which test proves it?
- 🟡 Rewrite as a testable requirement: "Uploads should be quick and safe."
- 🔴 Write an ADR with the template: "mini-kothok uses plain JavaScript for the widget, not Preact." Give two alternatives and one honest disadvantage.

## Check yourself

<details><summary>The code does something else than the design doc. Which one is wrong?</summary>

By the order above the design doc is stronger, so usually the code. But if the code is the better idea, change the document in the same pull request.
</details>

<details><summary>Why not edit an old ADR?</summary>

Then nobody can see what was believed at that time, or why older code looks as it does.
</details>

## Summary

SRS says *what*, architecture says *how it fits*, ADRs say *why*, and traceability proves that it was built and tested. Documents live in Git and change together with the code.
