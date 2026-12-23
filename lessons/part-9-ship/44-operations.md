# Lesson 44: Operations: backup, load test, incidents

**Feature:** REL-2 to REL-4 · 📐 taught from the design

## What

**Operations** is everything after "it is online": backups, watching, load tests, and calm work when something breaks.

## Why

One server means one disk. It *will* have a bad day. The question is only whether you practised.

## Picture

<!-- viz:44 -->

```
 every night:  pg_dump + files ─► storage OUTSIDE the server ─► keep 7 daily, 4 weekly
 sometimes:    take a backup ─► restore into an empty place ─► compare ─► "it works"
 always:       health checks · p50/p95 · disk space · errors
```

## Step by step: backups

**1. Outside the server.** A backup on the same disk dies with it.

**2. Keep several.** If somebody deletes data on Monday and you notice on Thursday, yesterday's copy has the same hole.

**3. A backup that was never restored is only a hope.** The restore must be practised before real users come (NFR-R-03).

**4. Two honest questions:**

| Question | With nightly backups |
|---|---|
| How much data can we lose? (**RPO**) | Up to one day |
| How long are we down? (**RTO**) | Measure it in the drill |

**5. Redis?** Its cache can be lost. Its waiting jobs are nice to have, and sources that hang can be started again.

## Drill: back up and restore

In mini-kothok:

```bash
bash backup-drill.sh
```

It saves the database, restores it into a second empty database, and compares the counts. Read [backup-drill.sh](../../mini-kothok/backup-drill.sh): it is 25 lines.

## Step by step: load test (REL-2)

The goal: 10 chats and 3 calls at the same time, with the latency targets still true, also in the busy evening hour.

1. Send realistic questions, not the same one (the cache would answer everything).
2. Go up slowly: 1, 5, 10, 20.
3. Watch p95, CPU and memory. Where does the curve bend?
4. On a shared VPS, watch **CPU steal**: time that other customers of the same machine take from you.

If it fails: a bigger server, voice on its own machine, or fewer test runs in the evening.

## Step by step: when it breaks

```
 1 Calm down, look: what exactly does the customer see? since when?
 2 What changed? (a deploy? a provider? a full disk?)
 3 Stop the pain first: roll back the version, switch the provider
 4 Then find the cause: follow the request id through the logs
 5 Write it down: what happened, why, what stops it next time. No blaming.
```

Useful commands: `docker compose ps` · `docker compose logs --since 10m api` · `docker stats --no-stream` · `df -h`

## Health checks

A health check should answer: "can this program do its work?" Docker restarts a program that **ends**. A program that hangs is only marked `unhealthy`; Compose alone does not restart it. Somebody, or something, must watch.

**This really happened here.** Redis was stopped for some seconds. In laptop mode, the worker runs *inside* a reload helper that restarts it after you save a file. The worker crashed, but the helper stayed alive. So Docker saw a living container, showed `unhealthy`, and did nothing. All new sources stayed `pending`. In production mode there is no helper: the worker ends, Docker restarts it, and after a few seconds jobs run again. Same code, different wrapper, different result.

## In Kothok

[architecture §11.7](../../../kothok/docs/02-architecture/architecture.md) · tasks REL-2, REL-3, REL-4 · risks R-15, R-19, R-20 in the [risk register](../../../kothok/docs/risk-register.md)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-44 -->

## Practice

- 🟢 Run the drill. How big is the file? How long did it take? (`time bash backup-drill.sh`)
- 🟡 A real accident: in `blue-shop`, add a source, run the drill, delete the source in the database, and bring back only this row from the backup. (Hint: restore into a second database and copy it from there.)
- 🔴 Write a small load test from [bench.py](../../mini-kothok/bench.py): 1, 5 and 10 connections at the same time, with a new question each time. Make a table of p50 and p95. Stop at 10, your laptop has other work too.

## Check yourself

<details><summary>Why not restore the backup straight over the live database?</summary>

If the backup is broken, you have lost both. And everything since last night would be gone. First restore beside it, look, then decide.
</details>

## Summary

Back up outside, practise the restore, load-test before the customers do it. In a crisis: first stop the pain, then search the cause, then write it down.

---

← [43 Deployment: VPS, HTTPS, Vercel](../part-9-ship/43-deployment.md) · [Syllabus](../../SYLLABUS.md) · [45 Final project](../part-9-ship/45-final-project.md) →
