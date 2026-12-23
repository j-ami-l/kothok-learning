# When things break

First, always these three:

```
 docker compose ps            Is every box up and healthy?
 docker compose logs api      What does the LAST error say? Read the bottom first.
 What did I change last?      git status, git diff
```

## Docker

| You see | Probably | Do |
|---|---|---|
| `port is already allocated` | Another program has this port | `ss -ltnp`, then stop it or change the left number in `ports` |
| `set ... in .env` / `copy .env.example to .env` | No `.env` file | `cp -n .env.example .env` |
| api restarts again and again | Error at start | `docker compose logs --tail 30 api` |
| Changed the code, nothing happens | File is not mounted, or image is old | `docker compose up -d --build api` |
| Changed `db/init`, nothing happens | It runs only with an empty volume | Use a migration instead |
| `connection refused` to `localhost` inside a container | localhost is the container itself | Use the service name: `db`, `redis` |
| Container killed, exit code 137 | Out of memory | `docker stats --no-stream` |
| Disk is full | Old images | Look with `docker system df` before you delete anything |

## Data and jobs

| You see | Probably | Do |
|---|---|---|
| Source stays `pending` | Worker is not running, or the job was never put in the queue | `docker compose ps worker`, then its logs |
| Jobs hang after Redis was stopped | The reload helper lives, the worker inside is dead | `docker compose restart worker` |
| Changed worker code in **Kothok**, old behaviour stays | The worker still runs with the old `arq --watch` command, which never reads the code again | Get the version of `docker-compose.override.yml` that uses `watchfiles`, then `docker compose up -d worker` |
| Source is `failed` | Reason is in the row | Read it before you try again |
| Query gives **no rows**, but the data exists | RLS: no workspace set | Use `tenant_session`, or `set_config` in psql |
| `new row violates row-level security policy` | Writing into another workspace | Good! Find out why your code tried |
| `permission denied for table` | Weak role, on purpose | Is a migration missing a GRANT, or is this forbidden? |
| Alembic: `Multiple head revisions` | Two migrations have the same parent | Point one `down_revision` to the other |

## Answers

| You see | Probably | Do |
|---|---|---|
| Always "not sure" | Nothing is approved, or no live version | Check approval, then version, then release |
| Old price | Old version is live, or a cache key without release | Read the `outcome`: `cache_hit`? |
| Wrong price, very quickly | `fact_hit` with a wrong match | See [lesson 28](../lessons/part-6-latency/28-cache-facts-rerank.md), issue 74 |
| Two shops see the same answer | Workspace missing in the cache key | Stop everything and repair this first |
| `Too many messages` | Rate limit: 20 per minute per connection | Wait one minute |
| First answer slow, next ones quick | Connections and models warm up | Normal; warm up at start |

## Browser

| You see | Probably |
|---|---|
| 401 | Not logged in, or cookie not sent (`credentials: "include"`) |
| 403 on POST, but GET works | CSRF header missing |
| CORS error | Frontend address is not in the allowed list. First check if the API itself failed with 500 |
| WebSocket closes at once, 403 | Origin is not allowed: `127.0.0.1` and `localhost` are different! |
| WebSocket is refused (HTTP 403 in the browser; the code says 4401) | Session not valid, or wrong Origin |
| Microphone does not work | Needs HTTPS or `localhost`, and permission |

## How to ask for help

1. What did I want?
2. What did I do? (exact command)
3. What happened? (exact error text, not "it does not work")
4. What did I already try?

Half of the time, writing this down shows you the answer.
