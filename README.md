# Kothok Learning Project

Learn the **complete, finished Kothok**, from "what is a server?" to "why is the answer fast and safe?".
Lessons link to the real code of [Kothok](https://github.com/DeadlineDodgers/Kothok), and use its design documents for parts that have no code yet. You can break anything in this folder. It never touches the real project.

## Get this folder

```bash
git clone https://github.com/j-ami-l/kothok-learning.git
cd kothok-learning
python3 practice/check.py
```

That is all you need for the labs. **Read the lessons on the website**, there every link and picture works: https://j-ami-l.github.io/learn-kothok/

Links to `../kothok` in the Markdown files need the Kothok project **next to** this folder. You need it also to build the website yourself:

```bash
git clone https://github.com/DeadlineDodgers/Kothok.git ../kothok
```

If the build says `not found in the file`, Kothok has changed since the lesson was written. The labs and the website online still work.

## Read it as a website

**On the internet:** https://j-ami-l.github.io/learn-kothok/

This is the best way: animated diagrams, code walks (real files side by side, with a line from the calling code to the called code), interactive pictures, a map of how the files are connected, search, and your progress. It is made with React. No login, no Docker. Run this in this folder:

```bash
python3 learn.py
```

It opens http://localhost:8200. Only your laptop can see it. Stop it with `Ctrl+C`. After you change a lesson, start it again: it builds only when something changed (about 25 seconds).

To put your newest version on the internet, run `python3 learn.py --publish`. It sends only the finished pages.

**বাংলা:** press the **বাংলা** button at the top. The same lesson opens in Bangla. Press **English** to go back. Your progress is shared.

## How the folder works

```
 READ a lesson ──► DO the practice ──► SEE it in mini-kothok ──► FIND it in real Kothok
  (lessons/)        (practice/)         (mini-kothok/)            (../kothok/)
```

| Folder | What is inside |
|---|---|
| [SYLLABUS.md](SYLLABUS.md) | The full plan: 45 lessons in 10 parts, and why they are in this order |
| [PROGRESS.md](PROGRESS.md) | Your checklist. Tick a box when you can *explain* the lesson |
| `lessons/` | The lessons, simple to deep |
| `deep-dives/` | Six pages with real measurements: [API speed](deep-dives/d1-how-fast-is-the-api.md) · [many people at once](deep-dives/d2-many-people-at-once.md) · [how a page loads](deep-dives/d3-how-a-page-loads.md) · [bundling](deep-dives/d4-how-bundling-works.md) · [the design documents](deep-dives/d5-how-we-keep-the-design-documents.md) · [every connection](deep-dives/d6-every-connection.md) |
| `guides/` | 20 guides from zero to deep, and [the beginner's road](guides/g00-road.md) that puts everything in order: Docker, Python, FastAPI, Pydantic, PostgreSQL, SQLAlchemy, Redis, RAG, embeddings, search, AI models, React, Next.js, tests, voice. Start with [FastAPI from zero](guides/g02-fastapi-zero.md), or find a topic on [the map](guides/g17-toolbox.md) |
| `first-app/` | A tiny backend in four steps: API, then database, then Redis, then a worker. [Guide 19](guides/g19-first-app.md) builds it with you |
| [experiments/](experiments/README.md) | Small programs to try and measure: FastAPI, the database, the idea of React's state, and sound |
| `bn/` | The same lessons, guides and deep dives in Bangla |
| `practice/` | Small coding exercises that check themselves |
| [mini-kothok/](mini-kothok/README.md) | A small working copy of Kothok's ideas, built in 9 steps with Docker |
| `reference/` | [Words](reference/glossary.md) · [commands](reference/commands.md) · [every dependency and why](reference/dependencies.md) · [every decision and why](reference/decisions.md) · [when things break](reference/troubleshooting.md) |
| `learn.py`, [web/](web/README.md) | The website: how to start it, how it is made, and how to add a page or a picture |
| [BUILD-LOG.md](BUILD-LOG.md) | What was done in this folder, why, and what went wrong |

## Start now (5 minutes)

1. On the website, press **Start here**: it shows what to read, what comes next, and where you are. Without the website, open [the beginner's road](guides/g00-road.md). Its first stop is [Lesson 01](lessons/part-0-big-picture/01-what-is-kothok.md).
2. See your exercises:

```bash
python3 practice/check.py
```

3. Tick lesson 01 in [PROGRESS.md](PROGRESS.md), then save it with Git:

```bash
git commit -am "docs: finish lesson 01"
```

You need `python3`, `git`, `docker`, and for the website Node.js with `pnpm`. 

## Three rules for learning well

1. **Guess first.** Before you run a command, say what you think will happen.
2. **Break it on purpose.** Every lesson has something to break.
3. **Explain it out loud.** If you can't say it in easy words, read it again.
