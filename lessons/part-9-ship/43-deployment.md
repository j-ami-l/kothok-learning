# Lesson 43: Deployment: VPS, HTTPS, Vercel

**Feature:** REL-1 · 📐 taught from the design

## What

**Deployment** brings the program from your laptop to a server that everybody can reach.

## Why after v1.0?

Paying for a server with nothing to deploy is waste. Compose runs the same on both, so laptops come first ([ADR-0022](../../../kothok/docs/03-decisions/adr/0022-deployment-contabo-vps-vercel.md)). The danger: some problems appear only online (HTTPS, cookies, microphone, UDP). So deploy at least a week before the big day.

## Picture

<!-- viz:43 -->

```
 merge to main ─► CI green ─► build images ─► registry (ghcr.io, tag = commit)
                                                  │
     VPS:  pull ─► migrate ─► up -d ─► healthy? ──┤
                                        │ no      │ yes
                                        ▼         ▼
                              start the old tag   done

 app.domain ─► Vercel       api.domain ─► VPS ─► Caddy ─► api
```

## Step by step

**1. Where?** Backend on a **VPS** (a rented Linux computer) in Singapore: 6 vCPU, 12 GB. Frontend on **Vercel**. Vercel is great for pages, but has no long-running workers and no UDP for voice.

**2. Domain and DNS.** DNS is the phone book: `api.domain → 203.0.113.5`. Cookies must be shared between `app.` and `api.`, so both need the same main domain.

**3. HTTPS with Caddy.** A **reverse proxy** stands at the door, does the encryption, and passes requests inside. Caddy gets the certificate by itself.

**4. Close everything else.** Open: 80, 443, LiveKit's ports, SSH with a key only. Database and Redis have **no** `ports:` line at all.

Trap: Docker writes its own firewall rules, so a published port can be open although `ufw` says it is closed. Check your own server **from outside**.

**5. Production settings.** `APP_ENV=production`: no dev login, no API docs page, `Secure` cookies, no start with the default secret. All secrets come from the environment.

**6. Memory limits.** 12 GB, about 8.3 GB given out (database 2, worker 2, voice 1.5, api 1.25...). Without limits, one crawl can make Linux kill the database.

**7. Deploy the image that was tested.** Build once in CI, with the commit id as tag. Never build on the server. **Rollback** = start the old tag.

**8. Migrations and rollback.** The new database must also work with the *old* code for a while. So: first add the new column, then use it, and remove the old one in a later release.

## Drill: production style on your laptop

mini-kothok has a production file ([compose.prod.yml](../../mini-kothok/compose.prod.yml)) and a [Caddyfile](../../mini-kothok/deploy/Caddyfile). It uses another project name, so your normal mini-kothok stays as it is.

```bash
docker compose -p mini-prod -f compose.yml -f compose.prod.yml up -d --build --wait
```

```bash
docker compose -p mini-prod -f compose.yml -f compose.prod.yml ps
```

Look at the ports: only Caddy has one to the outside (8443). Then:

```bash
curl -ki https://localhost:8443/health
```

`-k` accepts Caddy's home-made certificate. On a real domain you never need it.

Clean up (`-v` deletes only the `mini-prod` data):

```bash
docker compose -p mini-prod -f compose.yml -f compose.prod.yml down -v
```

## In Kothok

[architecture §11](../../../kothok/docs/02-architecture/architecture.md): services, limits, ports, flow. Task REL-1. The planned files are `deploy/docker-compose.prod.yml`, `deploy/Caddyfile`, `deploy/livekit.yaml`.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-43 -->

## Practice

- 🟢 Do the drill. Try to reach the database from your laptop. You can't. Why?
- 🟡 Log in through 8443 with `curl -ki` and find `Secure` in the cookie line. Compare with port 8100.
- 🔴 Naming both `-f` files means the override file is **not** loaded. List everything that is different because of it.

## Check yourself

<details><summary>Why is "git pull and build" on the server a bad deployment?</summary>

It needs a lot of memory on the live machine, the result can differ from what CI tested, and going back means building again while customers wait.
</details>

## Summary

Same Compose, more closed. One door with HTTPS, memory limits, tested images, and a quick way back to the old version.

---

← [42 System design, all together](../part-9-ship/42-system-design.md) · [Syllabus](../../SYLLABUS.md) · [44 Operations: backup, load test, incidents](../part-9-ship/44-operations.md) →
