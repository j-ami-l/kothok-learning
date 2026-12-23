# Lesson 02: How programs talk

**Feature:** F0 · 🧱 the code is in Kothok today

## What

A web product is many programs that send messages to each other. This lesson gives you the words used in every other lesson.

## Why

"The frontend calls the API, which enqueues a job for the worker" is a normal sentence in this project. After this lesson it will be easy.

## Picture: a restaurant

<!-- viz:02 -->

```
 Customer ──► Waiter ─────────► Store room        Kitchen
 (browser)    (API server)      (database)        (worker)
                  │                                  ▲
                  └── order slip on the board ───────┘
                         (Redis queue)
```

| Restaurant | Program | In Kothok |
|---|---|---|
| Customer's table | **Frontend**: what you see in the browser | Next.js, port 3000 |
| Waiter | **Backend / API**: takes requests, gives replies | FastAPI, port 8000 |
| Store room | **Database**: keeps data safely | PostgreSQL, port 5432 |
| Order board | **Queue**: a list of work to do | Redis, port 6379 |
| Kitchen | **Worker**: does slow work | arq worker |
| Warehouse | **File storage** | SeaweedFS |

A **port** is a door number. One computer has many programs; the port says which one you want.
`localhost` means "this same computer".

## Step by step: one request

An HTTP request has a **method**, a **path** and sometimes a **body**.

| Method | Meaning |
|---|---|
| GET | Give me something |
| POST | Create or do something |
| PUT / PATCH | Change something |
| DELETE | Remove something |

The reply has a **status code**:

| Code | Meaning | In our project |
|---|---|---|
| 200 / 201 | OK / created | Source added |
| 401 | Who are you? | No login cookie |
| 403 | I know you, but no | Reviewer tries an owner action |
| 404 | Not found | Another shop's source looks like this too |
| 409 | Conflict | Publishing a version that is not ready |
| 422 | Your data has the wrong shape | Missing title |
| 500 | We broke | A bug |

Data travels as **JSON**, which is text like `{"title": "Delivery"}`.

HTTP is one question, one reply. For chat we want words to arrive one by one, so we use a **WebSocket**: a line that stays open, like a phone call ([lesson 24](../part-5-answers/24-streaming-chat.md)).

## Try it

Start mini-kothok (see its [README](../../mini-kothok/README.md)), then:

```bash
curl -i http://localhost:8100/health
```

`curl` is a browser without a screen. `-i` shows the status line. You should see `200`.

```bash
curl -i http://localhost:8100/sources
```

Now you should see `401`, because you are not logged in.

## In Kothok

- API start: [main.py](../../../kothok/backend/app/main.py). All paths start with `/api/v1`.
- Services list: [docker-compose.yml](../../../kothok/docker-compose.yml)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-02 -->

## Practice

- 🟢 Run both commands. Find the status code and the `content-type`.
- 🟡 Log in and keep the cookie: `curl -i -c /tmp/jar http://localhost:8100/login -H 'content-type: application/json' -d '{"workspace":"red-shop"}'`. Then ask for `/sources` with `-b /tmp/jar`. What changed?
- 🔴 Why must reading a 200-page PDF not happen inside the POST request? Give two reasons, then check in [lesson 16](../part-4-knowledge/16-background-jobs.md).

## Check yourself

<details><summary>401 or 403: which one means "please log in"?</summary>

It is 401. With 403 the server knows who you are, but you may not do this.
</details>
<details><summary>Why would another shop's source return 404 and not 403?</summary>

403 says "it exists, but it is not yours". That already leaks information.
</details>

## Summary

The browser asks, the API answers, the database remembers, and the worker does slow work. HTTP is question and reply. A WebSocket is a line that stays open.

---

← [01 What is Kothok?](../part-0-big-picture/01-what-is-kothok.md) · [Syllabus](../../SYLLABUS.md) · [03 A tour of the finished Kothok](../part-0-big-picture/03-tour-of-finished-kothok.md) →
