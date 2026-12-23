# Lesson 06: Git, step by step

**Feature:** F0-1 · 🧱 the code is in Kothok today

## What

**Git** saves the history of a folder. Each saved point is a **commit**. A **branch** is a line of commits where you can work without disturbing others.

## Why

You can go back, see who changed what and why, and three people can change the same project safely.

## Picture

<!-- viz:06 -->

```
 main  ●─────────────────────────────●  v0.2     always ready to show
        \                           /
 dev     ●────●────●────●────●─────●             everyone's work joins here
               \            /
 feature/F2-..  ●──●──●────┘  PR: review + CI, then squash into one commit
```

Where a change lives:

```
 Working folder ──git add──► Staging area ──git commit──► Local history ──git push──► GitHub
   (editing)                  (chosen)                      (saved)                   (shared)
```

## Step by step: everyday work

| Step | Command |
|---|---|
| 1. What changed? | `git status`, `git diff` |
| 2. New branch | `git switch -c feature/F3-facts` |
| 3. Choose files | `git add backend/app/modules/facts` |
| 4. Save | `git commit -m "feat(facts): add review status"` |
| 5. History | `git log --oneline --graph` |
| 6. Undo an unsaved change | `git restore file.py` (your edit is lost!) |
| 7. Undo a shared commit | `git revert <id>` (makes a new, opposite commit) |

## Commit messages have a shape

```
 feat(sources): add file upload
  │      │            └── what, short, like a command
  │      └── which part
  └── kind: feat, fix, docs, test, chore, refactor
```

In Kothok a **hook** checks this. A hook is a small script Git runs by itself: [check-commit-msg.sh](../../../kothok/scripts/check-commit-msg.sh).

## When two people change the same line

Git cannot choose, so it stops: a **merge conflict**.

```
<<<<<<< HEAD
Delivery in Dhaka: 65 taka
=======
Delivery in Dhaka: 70 taka
>>>>>>> feat/new-price
```

1. Ask: which one is *true*? Talk to the person if needed.
2. Keep the right line. Delete the three marker lines.
3. `git add prices.txt`, then `git commit`.

## Story from Kothok: two migrations, one parent

Two branches each added a database migration after the same one. Git saw **no conflict**, because they were different files. But the database had two "next steps". CI has a check for *one Alembic head*, and the fix was to point one migration behind the other. Lesson: "no conflict" does not mean "correct". That is why CI runs after merging.

## In Kothok

- Branch rules: [CONTRIBUTING.md](../../../kothok/CONTRIBUTING.md) and [ADR-0025](../../../kothok/docs/03-decisions/adr/0025-git-flow-main-dev-feature.md)
- PRs into `dev` are **squash-merged**: ten small commits become one clean one.
- Never commit secrets. A deleted secret is still in the history.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-06 -->

## Practice: the playground

From the `kothok-learning` folder:

```bash
bash practice/git-playground.sh
```

- 🟢 `cd playground`, then `git log --oneline --graph --all`. Draw what you see.
- 🟡 `git merge feat/new-price`. Solve the conflict and commit.
- 🔴 Undo your merge **without** deleting history: `git revert -m 1 HEAD`. Then look at `prices.txt` and the log. Why does `revert` make a new commit?

Remove it when you finish: `rm -r playground`.

## Check yourself

<details><summary>Difference between commit and push?</summary>

Commit saves on your computer. Push sends saved commits to GitHub.
</details>
<details><summary>Why is `main` protected?</summary>

It must always be ready to show. Changes enter only through a reviewed PR with green checks.
</details>

## Summary

Commit small steps with clear messages, on a branch, and join through a reviewed PR. A conflict is a question about what is true, and only people can answer it.

---

← [05 The issue sequence, F0 to v1.1](../part-1-planning/05-issue-sequence.md) · [Syllabus](../../SYLLABUS.md) · [07 Docker basics](../part-2-docker/07-docker-basics.md) →
