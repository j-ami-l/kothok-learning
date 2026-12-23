# Lesson 33: The dashboard: Next.js, bn/en, typed client

**Feature:** F0-6, F0-8 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 14: TypeScript and React from zero](../../guides/g14-typescript-react.md)

## What

The **dashboard** is where the owner works: sources, facts, agent, tests, conversations. It is built with **Next.js** (a React framework) and **TypeScript** (JavaScript that checks types).

## Why these tools

| Tool | Problem it solves |
|---|---|
| React | The page is made of parts ("components") that redraw when data changes |
| Next.js | Public pages come ready from the server, so Google can read them |
| TypeScript | Finds `source.titel` before the user does |
| Tailwind | Styles as short words in the component, no far-away CSS files |
| next-intl | Every text in Bangla **and** English |
| openapi-typescript + openapi-fetch | The first makes TypeScript types from the API's description, the second uses them for every call |

## Picture: one truth for the API

<!-- viz:33 -->

```
 Python schemas ─► openapi.json ─► schema.d.ts ─► apiClient.GET("/api/v1/sources")
  (Pydantic)        (FastAPI)       (generated)         │
                                                        └─ a wrong path or field = red line in the editor
 CI makes schema.d.ts again. Different from the saved file? ─► red X
```

Nobody writes API types by hand, so backend and frontend cannot drift apart silently.

## Step by step

**1. Server and client components.** By default, a Next.js component runs on the server. `"use client"` at the top means: it needs the browser, because it has clicks and state. The server still draws its first HTML, then the browser takes over ([guide 15](../../guides/g15-nextjs.md)). The public page is server work; the dashboard is client work.

**2. Two languages.** The address contains the language: `/bn/sources`, `/en/sources`. Texts are in message files. A component says `t("title")` and never `"Sources"`. A test checks that both files have exactly the same keys. Bangla letters are taller, so they need their own font and more line height.

**3. The API client** ([client.ts](../../../kothok/frontend/src/api/client.ts), 40 lines, read it all) sends the cookie and adds the CSRF header to every changing request. In one place, so nobody can forget it.

**4. Show progress: polling.** The page asks "is it done?" every 3 seconds, only while something is still working.

**The bug that teaches it (PR 89):**

```
 every 3 s:   ask 1 ──────── slow ────────────► "pending"  (arrives last!)
              ask 2 ──► "done"
 page shows:  done ... and then pending again
```

Two repairs in [SourcesManager.tsx](../../../kothok/frontend/src/components/SourcesManager.tsx):

- wait for the reply, **then** start the next 3 seconds, so requests never overlap;
- give every request a number (`listVersion`) and ignore old replies.

**5. Four states, always.** Loading, ready, empty, error. A page without an error state shows a white screen on a bad connection.

**6. Security is not here.** Next.js does no login check and touches no data. It may hide a button, but the API decides.

In the finished product, forms use react-hook-form + zod, tables use TanStack Table, and server data uses TanStack Query ([ADR-0020](../../../kothok/docs/03-decisions/adr/0020-nextjs-shadcn-next-intl.md)). They are not in `package.json` yet.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-33 -->

## Practice: lab `i18n`

- 🟢 `flat_keys` · 🟡 `missing_translations` · 🔴 `shown_list` (the polling bug)

```bash
python3 practice/check.py i18n
```

🔴 mini-kothok's page ([index.html](../../mini-kothok/app/static/index.html)) is plain JavaScript. Find where it loads the lists. Can a slow old reply win there too? Repair it with a version number.

## Check yourself

<details><summary>Why generate types, when TypeScript types are easy to write?</summary>

Handwritten types are a promise nobody checks. When the backend renames a field, they lie, and the error appears at the customer's.
</details>

## Summary

The dashboard is React parts with generated API types, two complete languages, and the backend as the only judge. When you poll, never let an old reply win.

**Go deeper, from zero:** [Guide 14: TypeScript and React from zero](../../guides/g14-typescript-react.md) · [Guide 15: Next.js, two languages and Tailwind](../../guides/g15-nextjs.md)

---

← [32 Readiness Score, gates, report](../part-7-verification/32-readiness-score.md) · [Syllabus](../../SYLLABUS.md) · [34 The chat widget](../part-8-customers/34-widget.md) →
