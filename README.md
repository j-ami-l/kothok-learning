# Kothok Learning Project

Learn the **complete, finished Kothok**, from "what is a server?" to "why is the answer fast and safe?".
Lessons link to the real code in [`../kothok`](../kothok/README.md), and use its design documents for parts that have no code yet. You can break anything in this folder. It never touches the real project.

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
| `practice/` | Small coding exercises that check themselves |
| [mini-kothok/](mini-kothok/README.md) | A small working copy of Kothok's ideas, built in 9 steps with Docker |
| `reference/` | [Words](reference/glossary.md) · [commands](reference/commands.md) · [every dependency and why](reference/dependencies.md) · [every decision and why](reference/decisions.md) · [when things break](reference/troubleshooting.md) |
| [BUILD-LOG.md](BUILD-LOG.md) | What was done in this folder, why, and what went wrong |

## Start now (5 minutes)

1. Read [Lesson 01](lessons/part-0-big-picture/01-what-is-kothok.md).
2. See your exercises:

```bash
python3 practice/check.py
```

3. Tick lesson 01 in [PROGRESS.md](PROGRESS.md), then save it with Git:

```bash
git commit -am "docs: finish lesson 01"
```

You need `python3`, `git` and `docker`. You already have all three.

## Three rules for learning well

1. **Guess first.** Before you run a command, say what you think will happen.
2. **Break it on purpose.** Every lesson has something to break.
3. **Explain it out loud.** If you can't say it in easy words, read it again.
