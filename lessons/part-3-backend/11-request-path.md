# Lesson 11: The path of one request

**Feature:** F0-4 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 2: FastAPI from zero](../../guides/g02-fastapi-zero.md)

## What

The journey of one request through the backend, door by door.

## Why

Every bug lives at some door. If you know the doors, you know where to look.

## Picture

<!-- viz:11 -->

```
 Browser ─► CORS ─► CSRF ─► Request ID ─► Router ─► Dependencies ─► Service ─► tenant_session ─► DB
            from    really   give it a     which     who are you?   business   only this
            our     our       number       function  which role?    rules      workspace
            site?   page?                                │
                                                         └─ 401 / 403 stops here
 any error ─────────────────────────────────► one shape: {code, message, details}
```

## Step by step: "add a source"

`POST /api/v1/sources/url` with `{"url": "https://shop.example"}`

1. **CORS**: the browser asks if our frontend's address may call the API. *CORS = rules about which website may read replies from another address.*
2. **CSRF**: a changing request must bring a secret copy from our page ([lesson 14](../part-3-backend/14-auth.md)).
3. **Request ID**: a number for this request, written in every log line. One search shows its whole story.
4. **Router** ([router.py](../../../kothok/backend/app/modules/sources/router.py)): only HTTP. It reads input and picks status codes.
5. **Schema** (Pydantic): checks the shape. A bad URL gives 422 before our code runs.
6. **Dependencies**: `require_role("owner", "staff")` finds the user and checks the role.
7. **Service** ([service.py](../../../kothok/backend/app/modules/sources/service.py)): the business rules. It knows nothing about HTTP.
8. **tenant_session**: a transaction that sees only this workspace ([lesson 13](../part-3-backend/13-tenant-isolation.md)).
9. The reply goes back through the same doors.

In [main.py](../../../kothok/backend/app/main.py) the middleware lines look upside down: the **last added runs first**.

## Why routers and services are separate

```
 HTTP router ───┐
 Worker job ────┼──► service: create_source(...)
 Test ──────────┘
```

The rule is written once and used three ways.

## Folders by feature, not by type

```
 modules/sources/   router.py  service.py  models.py  schemas.py  jobs.py
 modules/agents/    router.py  service.py  models.py  schemas.py
```

Everything about sources is together, so person A and person B rarely touch the same files. One module may call another module's **service**, but never read its tables. This is a **modular monolith**: one program with strict rooms inside ([ADR-0008](../../../kothok/docs/03-decisions/adr/0008-modular-monolith-domain-modules.md)). Microservices would add network calls and many deployments for a team of three.

## Settings and errors

- [config.py](../../../kothok/backend/app/core/config.py) reads environment variables once and checks them. In production it **refuses to start** with the default secret. Failing at start is better than running unsafely.
- [errors.py](../../../kothok/backend/app/core/errors.py) gives every error one shape, so the frontend needs one way to show them.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-11 -->

## Practice

In mini-kothok:

- 🟢 Open <http://localhost:8100/docs>. FastAPI wrote this page from the code. Find `POST /sources` and its shape.
- 🟡 Send a bad body and read the 422: `curl -b /tmp/jar localhost:8100/sources -H 'content-type: application/json' -d '{}'` (make the cookie as in lesson 02).
- 🔴 Add `GET /sources/{source_id}` to `app/main.py`. Return 404 when it is missing. Then test it with the *other* shop's id. Did you write any code for isolation?

## Check yourself

<details><summary>Why does the service not return "status 404"?</summary>

A worker job also calls it, and a job has no status codes. The service raises an error with a name; the edge turns it into HTTP.
</details>

## Summary

A request passes doors: site, page, number, shape, identity, rules, data. Each door has one job. Routers speak HTTP; services know the business.

**Go deeper, from zero:** [Guide 2: FastAPI from zero](../../guides/g02-fastapi-zero.md) · [Guide 3: FastAPI the way Kothok uses it](../../guides/g03-fastapi-in-kothok.md) · [Guide 5: Pydantic, the guard for data](../../guides/g05-pydantic.md)

---

← [10 Async: waiting without blocking](../part-3-backend/10-async.md) · [Syllabus](../../SYLLABUS.md) · [12 Database and migrations](../part-3-backend/12-database-migrations.md) →
