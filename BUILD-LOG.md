# Build log: what was done here, why, and what went wrong

Written on 2026-12-23. The history is also in Git: `git log --oneline`.

```
 read Kothok ─► decide the order ─► build mini-kothok ─► labs ─► lessons ─► check everything
```

## Decisions

| Decision | Why | Price |
|---|---|---|
| A separate folder beside `kothok/` with its own Git | You can break things without fear | Links go out with `../` |
| Teach the **finished** product | You asked for the 100% version | Parts without code (📐) come from the design and may still change |
| Build a small working copy | You understand a queue when you see a job wait in it | It has toys: see the table in its [README](mini-kothok/README.md) |
| Toy model and toy embedding | No keys, no cost, same result each time | It sees letters, not meaning |
| Plain SQL and small files | You can read everything in a day | Kothok uses SQLAlchemy and Alembic |
| Labs use only Python itself | Nothing to install | Voice and crawler are practised as logic, not with real sound or websites |
| Other ports, memory limits | Kothok can run at the same time | — |

## What went wrong, and what it teaches

| # | What happened | Cause | Lesson learned |
|---|---|---|---|
| 1 | Search failed: `column reference "id" is ambiguous` | Two joined tables both have `id` | Write `c.id` as soon as there is a JOIN |
| 2 | That one error closed the whole chat | No `try` around a single answer | One bad answer must not end the line |
| 3 | The first source stayed `pending` forever | It was made before the worker existed | Same as Kothok's PR 87: follow the job |
| 4 | Two prices, both approved: the bot chose one | Conflicts were shown, but not blocked | Showing is not guarding. Now approval is refused (409) |
| 5 | An answer ran many lines together | Chunks joined sentences with a space | Keep line breaks: they are structure |
| 6 | The rate limit restarted by itself | The key changed after the first question | Give the visitor one id at the start |
| 7 | The benchmark showed **0.0 ms** | It measured the message "Too many messages" | Check the outcome before you trust a time |
| 8 | After Redis stopped for a moment, jobs hung | The laptop reload helper lived on while the worker inside was dead | `unhealthy` does not mean "restarted". See lesson 44 |
| 9 | A safety drill passed although the code was broken on purpose | `arq --watch` says "reloading" but keeps the old code in memory. Kothok's laptop setup used it too | After a change, prove that the new code runs. mini-kothok and Kothok (`docker-compose.override.yml`) now use `watchfiles`, which starts a new process |

## The website

| Decision | Why | Price |
|---|---|---|
| Lessons stay Markdown, the website is made from them | One truth, no copy that gets old | Start `learn.py` again after a change, or use `pnpm dev` |
| The website is a React app (Next.js, in `web/`) that is built into plain files. The first version was one Python script | Real addresses, one component for each kind of picture, types and tests. The same tools as Kothok's own frontend, so the site is an example too. No server and no login, so it can live on any host | It needs Node and `pnpm`, and a build takes about 25 seconds instead of one |
| Public on GitHub Pages, in its own repository that holds only the finished pages | Free, no server, and the course folder stays free of made files | Publishing is a command (`learn.py --publish`), not automatic |
| The course folder is public too: `j-ami-l/kothok-learning` | Visitors can do the labs, not only read. The history was searched for passwords, keys and private paths first | Everything committed here is public after a push: look at it before you push |
| Every picture is one YAML file in `web/content/`, with English and Bangla side by side | Git shows what changed, both languages are seen together, and the check finds lines that run through a box | You must learn a few short words (see `web/README.md`) |
| Bangla lessons are separate files in `bn/` | Easy to read and to change, also without the website | Two texts to keep the same. The check stops the build if headings, tables, code, links or diagram steps differ. It cannot see if a sentence is old |
| Code walks take the code from the real files when the site is built (`web/content/walks/`) | The shown code and line numbers are always the real ones. Small invented files are marked "example file" | If Kothok changes a shown line, the check fails and the walk needs a small repair |
| Every lesson and guide has a code walk before its practice. Lesson walks do not copy lab solutions (lesson 10 shows the main idea, `gather`). The walk in guide 13 does show the rag lab's solution. Parts that Kothok has not built yet (crawler, voice, call tokens, model grader) use example files marked "planned" | You see the code first, and the lab still makes you think | When Kothok builds these parts, the example files should be replaced by the real code |
| Technical words, commands and code stay English in Bangla | These are the words you meet in the code | Beginners need the word help (dotted words) |
| Reference pages, code pages and the text drawings stay English | They are lists and code, looked up while working | Bangla readers land on English pages there |
| Real numbers for speed and bundles | Measured on 2026-12-23 in temporary containers, which were removed | Your laptop will show other numbers |

## The tool guides

| Decision | Why | Price |
|---|---|---|
| Guides next to the lessons (17, later 19) | Lessons follow the product. FastAPI, React or RAG were only taught in pieces there: no dependency injection, no thread pool, no ASGI | Some ideas appear twice, once short and once deep. Guide 17 has the map |
| Two experiments in `experiments/` | You can check the numbers yourself | They need the images of Kothok, and you must stop them afterwards |
| The vector test uses random numbers | No model has been chosen yet (F11) | This is the hardest case for HNSW. Real texts give better hits. The guide says so |

## The beginner's review

The whole course was read again as somebody who knows none of the tools.

| Found | Repaired |
|---|---|
| Lessons and guides were two separate lists. Nobody said when to read which | [Guide 0](guides/g00-road.md): one road in ten stages. Every page shows the next stop. The check fails if a page is missing from it |
| Docker had only short lessons, while FastAPI, PostgreSQL and Redis had full guides | [Guide 18](guides/g18-docker.md), with numbers measured here |
| Each tool was explained alone. The jump to mini-kothok was too big | [Guide 19](guides/g19-first-app.md) and `first-app/`: the same app four times, one new tool each time |
| Guide links stood only at the end of a lesson, after the hard part | 14 lessons say at the top what to read first. Lessons 07, 08, 09, 14 and 24 had no guide link at all |
| Basic words (port, cookie, client, router, volume...) had no word help | 34 new words in both languages. Terminal basics are in guide 0 |
| AI search, React and voice pages, second reading: practice tasks that could not work on the toy model, a rate limit whose minute never ends, code 4401 that no browser ever sees, search times without an explanation | Corrected after measuring or running each one |
| The React guide used JavaScript that nobody had explained, and had nothing to run | Six pieces of JavaScript next to Python, and `experiments/react/` |
| Voice lessons spoke of frames without saying what sound is | "Sound as numbers" in lesson 36 |
| Voice was the only big topic without a zero-to-deep guide | [Guide 20](guides/g20-voice.md) and `experiments/voice/`: sound is made by the program, so no microphone, no key and no network are needed. The network delays and model times in it are invented, and the guide says so |

Price: guide 0 must be changed when a page is added, and `first-app/` repeats some code in each step on purpose.

Measured on 2026-12-23: 100 people who each wait 100 ms need 118 ms with `await`, 331 ms with threads and 10,147 ms with `time.sleep` inside `async def`.

## Checks that were run

| Check | Result |
|---|---|
| mini-kothok from an empty database, production style | Healthy; only port 8443 open; cookie has `Secure` |
| Rule tests: login, isolation, conflict, reviewer | 4 pass |
| 25 labs with their solutions | 75 of 75 pass |
| 25 labs without solutions | All "not started", no false ✓ |
| Backup, restore, compare | Same counts |
| `bench.py` | Model p50 about 430 ms (400 of it is a planned wait), cache about 4 ms |
| Widget on another address with hostile CSS | Keeps its own style; a wrong origin gets 403 |
| Website: every page, button and slider, at 1200 and 375 pixels | No errors, nothing wider than the screen |
| Bangla website: 51 pages and the start page, at 1200 and 375 pixels | No script errors, all text fits in its box. Found and fixed: the start page was wider than the screen, in both languages |
| Code walks: all 62 (348 steps), in both languages, at 1200 and 375 pixels | No errors, every lit line is visible. Found and fixed: on phones some lit lines were outside the code box |
| Tool guides: all 147 pages of both languages again, at 1200 and 375 pixels | No script errors, nothing wider than the screen. Fixed: two labels on the map of meaning covered each other |
| React website against the old one: the text of 153 pages | 137 the same, letter by letter. 16 differ only in better links, boxes to tick, one `\|`, and one heading |
| React website: 167 addresses at 1200 and 375 pixels, all 3196 steps of diagrams and walks | No errors, every lit line is visible. Found and fixed: the file map was wider than a phone |
| Project documents (54 `.md` files) at 1200 pixels in light and 375 pixels in dark | All diagrams are drawn and their text has enough contrast. Found and fixed: the site's own styles filled the boxes of the diagrams, so the text was hidden. A diagram now lives in its own shadow root |
| Links | `python3 tools/check_links.py` |

## Not covered by a running example

- Real models, real speech, LiveKit: they need accounts and the F11 results. The lessons teach the design, the lab teaches the logic.
- A real server. Lesson 43 has a laptop drill instead.
- Google login and roles: read them in the real Kothok code (lesson 14).

## When Kothok changes

Lessons with 🧱 describe the code of 2026-12-23 (`dev`, commit `78351c9`). When a 📐 feature is built, compare the lesson with the code, correct it, and change the label. Then change the same file in `bn/`. That is a good exercise too.
