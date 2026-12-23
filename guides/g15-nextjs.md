# Guide 15: Next.js, two languages and Tailwind

**For:** you read guide 14 · **Practice:** Kothok's dashboard, lab `i18n`

## What

**Next.js** is a framework around React. It adds pages with addresses, drawing on the server, and small files for the browser. **next-intl** adds languages. **Tailwind** adds styles.

## Why

React alone is a box of parts. You would still have to build routing, bundling, loading in pieces, and a server. Next.js has done this, and has made good decisions for you.

## Picture

<!-- viz:g15-server -->

## Level 1: zero

**1. Folders are addresses.**

| File in `src/app` | Address |
|---|---|
| `[locale]/(public)/page.tsx` | `/bn` |
| `[locale]/(public)/sign-in/page.tsx` | `/bn/sign-in` |
| `[locale]/(dashboard)/sources/page.tsx` | `/bn/sources` |

`[locale]` is a changing part: `bn` or `en`. `(dashboard)` in round brackets is only a group, it does not appear in the address.

**2. `layout.tsx` is the frame.** It stays when you go from page to page. The dashboard's menu lives there, so it is not loaded again.

## Level 2: medium

**3. Server and client components.** This is the most important idea in Next.js.

| | Server component (normal) | Client component |
|---|---|---|
| First line | nothing | `"use client"` |
| Runs | on the server | on the server for the first HTML, then in the browser |
| Can | read files, keep secrets | clicks, `useState`, `useEffect` |
| JavaScript for the visitor | none | yes |

Kothok's page is a server component with three lines, and puts the clickable part inside:

```tsx
export default async function SourcesPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  return <SourcesManager />;      // this one has "use client"
}
```

**4. Hydration.** The browser first gets finished HTML: you can read at once. Then JavaScript comes and connects the buttons. This is *hydration*. In between, the page looks ready but does not react ([deep dive 3](../deep-dives/d3-how-a-page-loads.md)).

**5. Two languages.** All texts are in `messages/bn.json` and `messages/en.json`. In the code there is only a name:

```tsx
const t = useTranslations("sources");
<h1>{t("title")}</h1>
```

A test compares both files, so no text can be missing in one language. The middleware sends `/` to the right language.

**6. Tailwind.** Styles are small class names: `rounded-lg bg-primary px-4 py-2`. You see the style where you use it, and unused styles are not sent. The function `cn(...)` joins classes, and the later one wins when two clash: [utils.ts](../../kothok/frontend/src/lib/utils.ts).

## Level 3: deep

**7. `"use client"` is a border, not a label.** Everything that this file imports also goes to the browser. Put the border as **low** as possible: a button, not the whole page. Look at the layout of Kothok's dashboard: `DashboardShell` is a client component, but the page inside is given to it as `children`, and so it can still be a server component.

**8. Secrets.** Only variables that begin with `NEXT_PUBLIC_` reach the browser, and those can be read by **everybody**. `NEXT_PUBLIC_API_URL` is fine. A key never is.

**9. The hydration mistake.** The first HTML from the server and the first drawing in the browser must be the same. `new Date().toLocaleTimeString()` gives different texts, and React complains. Draw such values after the first drawing, inside an effect.

**10. Why the dashboard asks the API from the browser.** The page could load data on the server too. Kothok asks from the browser, because the login cookie belongs to the API, and the page should refresh itself anyway. The price: HTML first, then JavaScript, then data. For the public pages speed matters more, and there static HTML is used.

**11. Bundles per page.** Next.js cuts the JavaScript by page, and shares the common part: 102 KB for all, 1.6 to 34 KB for each page more. See [deep dive 4](../deep-dives/d4-how-bundling-works.md).

**12. Bangla needs care in design.** Bangla letters are taller, with signs above and below. A tight `line-height` cuts them. Fonts are served from our own server (`@fontsource`), so no other company sees the visitor, and the joined letters are right.

**13. `output: "standalone"`.** The build then contains only the files that are needed to run. The Docker image becomes smaller, without the full `node_modules` ([next.config.ts](../../kothok/frontend/next.config.ts)).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g15 -->

## Practice

- 🟢 Which file draws `/en/settings/members`? Find it without starting anything.
- 🟡 Lab `i18n`: find missing texts.

```bash
python3 practice/check.py i18n
```

- 🔴 Search all files with `"use client"` in `frontend/src`. Is there one where the border could be lower? What would it save? (Look at the sizes in deep dive 4 first.)

## Check yourself

<details><summary>A server component needs a click. What do you do?</summary>

Move only the clickable part into its own file with "use client", and use it inside the server component.
</details>
<details><summary>Can a client component contain a secret, if nobody looks?</summary>

No. Everything in it is sent to every visitor, and anyone can read it with F12.
</details>

## Summary

Folders are addresses, layouts stay. Server components send no JavaScript, client components can react to clicks. Keep the client part small, texts in files, and secrets on the server.
