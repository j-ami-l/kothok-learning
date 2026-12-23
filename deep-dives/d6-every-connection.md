# Deep dive 6: Every connection in Kothok

**Kind:** the complete, finished product

## What

Kothok is about a dozen programs. They only work because they **talk**. This page shows every line between them: who starts, in which language (*protocol*), and what travels.

## Why

Most hard bugs live **between** two programs, not inside one. If you can say "this line is broken", you have half of the solution.

## Picture

Choose a story and press Play.

<!-- viz:d6-map -->

## The lines, one by one

| From → to | Protocol | Port | What travels | If it breaks |
|---|---|---|---|---|
| Dashboard → api | HTTPS, JSON | 8000 | Lists, forms, uploads | Red message, data is safe |
| Widget → api | **WebSocket** | 8000 | Question in, words out | The chat connects again |
| Browser ↔ LiveKit | **WebRTC** (UDP) | many | Sound | Use text chat |
| LiveKit ↔ voice agent | WebRTC | — | Sound | The call ends |
| api, worker, voice → PostgreSQL | SQL | 5432 | Facts, chunks, messages | Nothing works: the most important line |
| api → Redis | Redis | 6379 | Job slips, cache | No cache and no new jobs. Answers must continue |
| Redis → worker | Redis | 6379 | "Please read file 7" | Jobs wait, nothing is lost |
| api, worker → SeaweedFS | S3 over HTTP | 8333 | Files | Uploads are refused |
| api, voice → AI services | HTTPS | 443 | Question and evidence, sound | Another model, or "not sure" and a human |
| worker → customer website | HTTP(S) | 80, 443 | Pages to read | Source "failed", with a reason |

## How to choose a protocol

| You need | Use | Because |
|---|---|---|
| One question, one answer | HTTP | Simple, every tool knows it |
| Many small messages, both ways, for a long time | WebSocket | The line stays open |
| Live sound | WebRTC over UDP | A lost piece is skipped. Waiting for it would be worse |
| "Do this later" | A queue | The asker does not wait, and the job survives a restart |

## Inside Docker

Containers find each other **by name**: `db:5432`, not `localhost:5432`. Inside a container, `localhost` is the container itself. On your laptop the ports are open only for you (`127.0.0.1`). On the server only Caddy (80, 443), LiveKit and SSH are reachable ([lesson 43](../lessons/part-9-ship/43-deployment.md)).

## In Kothok

- Who starts first, and who waits for whom: [docker-compose.yml](../../kothok/docker-compose.yml)
- The planned lines to voice and AI: [architecture.md](../../kothok/docs/02-architecture/architecture.md)

## Practice

- 🟢 In the picture, play "Owner uploads a file". Which program works *after* the owner got the answer?
- 🟡 Start mini-kothok, stop one part (`docker compose stop worker`) and predict what still works. Then try it.
- 🔴 Draw a new line: a shop wants its orders shown in the answer. Who starts it? Which protocol? What happens if it is down?

## Check yourself

<details><summary>Why does sound use UDP and not TCP?</summary>

TCP sends lost pieces again and everybody waits. In a call an old piece of sound is useless.
</details>

<details><summary>Why does the api not call the worker directly?</summary>

The worker may be busy or restarting. The queue keeps the job safe until it has time.
</details>

## Summary

HTTP for questions, WebSocket for chat, WebRTC for sound, a queue for later, SQL for the truth. Know your lines, and you will find bugs quickly.
