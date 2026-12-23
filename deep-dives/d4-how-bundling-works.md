# Deep dive 4: How bundling works

**Kind:** measured on Kothok's real dashboard build, 2026-12-23

## What

You write many small files and use libraries with thousands more. A **bundler** (inside Next.js) reads them all and makes a few small files for the browser.

## Why

Kothok's `node_modules` folder is **745 MB**. The Sources page sends **136 KB**. That is about 5000 times less. Bundling is how this becomes possible.

## Picture

<!-- viz:d4-graph -->

## Step by step

**1. Start at the page.** The bundler opens `sources/page.tsx` and reads its `import` lines. Then the imports of those files, and so on. The result is a map of everything that is needed: the **module graph**.

**2. Translate.** TypeScript and JSX become normal JavaScript. Types disappear completely: they cost 0 bytes.

**3. Tree shaking.** Functions that nobody imports fall off, like dead leaves. `lucide-react` has more than a thousand icons, and only the ones we use stay.

**4. Split.** Code for all pages goes into **shared** files. Code for one page goes into its own file.

**5. Minify.** `const workspaceName = ...` becomes `const a=...`. No spaces, no comments.

**6. Compress.** For the journey, **gzip** replaces repeated text by short references. All JavaScript of the dashboard together: 975 KB becomes 306 KB.

**7. Fingerprint.** Each name gets a hash of the content, so the browser can keep the file ([deep dive 3](d3-how-a-page-loads.md)).

<!-- viz:d4-squares -->

## Real numbers: what each page downloads

<!-- viz:d4-pages -->

| Page | Only this page | First load, all together |
|---|---|---|
| Sources | 4.6 KB | 136 KB |
| Sign in | 3.6 KB | 135 KB |
| Chat | 1.8 KB | 134 KB |
| Home | 2.4 KB | 132 KB |
| Members | 3.3 KB | 126 KB |
| New workspace | 2.6 KB | 125 KB |
| Dashboard | 0.3 KB | 120 KB |
| Agent | 2.0 KB | 119 KB |

How to read it:

- **102 KB is shared by all pages.** It is mostly React and Next.js. You pay it once, and then the browser has it.
- **Our own code is tiny:** 0.3 to 4.6 KB per page.
- Between them (17 to 30 KB) are helpers such as translations and the API client.

So to make the dashboard smaller, look at **libraries**, not at our own lines.

## Why the widget cannot do the same

The dashboard is for one owner who comes every day. The widget is a **guest on somebody else's website**: every visitor pays for it, also those who never chat. 102 KB of React and Next.js would already be twice the limit of **50 KB**. So the widget uses Preact and loads the voice code only after a click on "Call" ([lesson 35](../lessons/part-8-customers/35-bundle-size.md)).

<!-- viz:35-budget -->

## In Kothok

- CI prints these sizes for every pull request: [frontend-ci.yml](../../kothok/.github/workflows/frontend-ci.yml)
- The decision for the widget: [ADR-0021](../../kothok/docs/03-decisions/adr/0021-widget-preact-shadow-dom.md)

## Practice

- 🟢 Run lab `bundle`, then compare with the picture above.

```bash
python3 practice/check.py bundle
```

- 🟡 Look at the real table yourself. This makes a new build in a temporary container (about one minute). Run it inside `kothok/`, when Kothok's image has already been built:

```bash
docker run --rm kothok-frontend pnpm build
```

- 🔴 A teammate wants to add a date library of 70 KB for one date on one page. Write three better ideas.

## Check yourself

<details><summary>Is a big node_modules folder a problem for customers?</summary>

No. Customers get only the bundle. It matters for your disk and for the time of the build.
</details>

<details><summary>Why not put everything into one file?</summary>

Then every small change makes the whole file new, and each page downloads code of all other pages.
</details>

## Summary

The bundler follows imports, throws away what nobody uses, splits by page, and packs the rest. Kothok's pages need 119 to 136 KB, and 102 KB of that is shared.
