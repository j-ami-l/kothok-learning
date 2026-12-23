# The learning website

React 19 + Next.js 16 + TypeScript. When it is built, it is **only files**: no server, no database, no login. Everybody who has the address can read it.

```
 lessons/ guides/ deep-dives/ bn/  (Markdown) ─┐
 web/content/  (diagrams, walks: YAML)         ├─► checks ─► next build ─► web/out/ ─► any web host
 ../kothok/    (the real code files)          ─┘  (vitest)   (React)       (HTML)      or learn.py
```

## Where is what?

| Folder | What is inside |
|---|---|
| `content/` | The pictures as text: `diagrams/`, `walks/`, and all small texts in English and Bangla |
| `lib/` | Reads the content. `course.ts` finds the pages, `markdown.tsx` draws them, `files.ts` finds how files are connected |
| `components/` | What you see and click: menu, search, diagram player, code walk player, `interactive/` |
| `app/` | The addresses. Each folder is a part of the address |
| `tests/` | The checks. If one fails, the site is not built |

## The addresses

| Address | Page |
|---|---|
| `/` | Goes to your language |
| `/en/` and `/bn/` | First page |
| `/en/start/` | "Start here": the guide for a new visitor. Its texts are in `content/start.yaml`, the stages come from `guides/g00-road.md` |
| `/en/lessons/23-grounded-answers/` | A lesson (the same way: `guides`, `deep-dives`, `reference`) |
| `/en/pictures/` | All diagrams, code walks and interactive pictures |
| `/en/files/` | The map of the files |
| `/en/files/kothok/.../engine-py/#L148` | One file, with line 148 marked, and the files it works with |
| `/en/files/kothok/docs/.../blueprint-md/` | A `.md` file, drawn as a document with its Mermaid diagrams. **Raw text** shows the original lines |

## Change something

| I want to… | Do this |
|---|---|
| change a lesson | Edit the Markdown file, and its twin in `bn/` |
| add a page | `pnpm new guides g21-nginx "Nginx"` makes both files |
| add a diagram | Make `content/diagrams/my-name.yaml` (copy a small one), then write `<!-- viz:my-name -->` in the lesson |
| add a code walk | The same with `content/walks/`. It takes the lines from the real files |
| see changes at once | `pnpm dev`, then open http://localhost:8201 |
| check everything | `pnpm check`, `pnpm typecheck`, `pnpm lint` |

## Put it on the internet

The site is public at https://j-ami-l.github.io/learn-kothok/ (GitHub Pages). To send a new version:

```bash
python3 ../learn.py --publish
```

It runs all checks, builds for the public address, stops if a page contains a folder path of this computer, and replaces the pages in the repository `j-ami-l/learn-kothok`. The account and repository are at the top of `learn.py`. The site also shows code from `../kothok` **as it is on your laptop now**, also changes that you have not committed.

For another host, build with its address and upload the folder `out/`. `SITE_BASE_PATH` is only needed when the site lives in a sub-folder:

```bash
SITE_URL=https://example.com SITE_BASE_PATH= pnpm build
```

Files with secrets (`.env`) are never shown; a test checks it.
