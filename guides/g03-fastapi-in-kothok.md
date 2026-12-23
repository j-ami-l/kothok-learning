# Guide 3: FastAPI the way Kothok uses it

**For:** you read guide 2 · **Practice:** the FastAPI experiment, lab `fastapi` 🟡

## What

Real programs need more than routes: who is asking, which role, where is the database, what happens at an error. FastAPI's answer is **dependency injection**: your function says what it needs, and FastAPI brings it.

## Why

Think of a surgeon. The surgeon says "scalpel" and does not run to the store room. If every route fetched its own things, one forgotten role check would open the door for everybody.

## Picture

<!-- viz:g03-deps -->

## Level 1: zero

**1. `Depends` means "run this first and give me the result".**

```python
async def current_user(x_token: Annotated[str | None, Header()] = None) -> User:
    if x_token not in USERS:
        raise AppError(401, "unauthorized", "Who are you?")
    return USERS[x_token]

@router.get("/sources")
async def list_sources(user: Annotated[User, Depends(current_user)]):
    ...
```

If `current_user` raises an error, `list_sources` never runs. The guard stands **before** the door.

**2. Two ways to write it.** Kothok writes `user: User = Depends(current_user)`. The newer way is `Annotated[User, Depends(current_user)]`. Both do the same.

## Level 2: medium

**3. Dependencies can need dependencies.** Kothok has a chain:

```
 get_settings ─► current_user ─► current_workspace_user ─► require_role("owner", "staff") ─► your function
   settings       401 if not       403 if no workspace        403 if the wrong role
                  signed in
```

In one request each one runs **once**, even if five others need it. FastAPI remembers the result until the request ends.

**4. A guard with a setting.** `require_role("owner")` is a function that **makes** a guard:

```python
def require_role(*allowed_roles):
    async def _check(user = Depends(current_workspace_user)):
        if user.role not in allowed_roles:
            raise ForbiddenError("Insufficient role for this action")
        return user
    return _check
```

**5. Lifespan: open once, close once.** Things that are expensive to open live as long as the program:

```python
@asynccontextmanager
async def lifespan(app):
    app.state.queue = await create_pool(...)   # at the start
    yield                                      # the program serves requests
    await app.state.queue.aclose()             # at the end
```

mini-kothok opens its database pool and its queue here. Kothok opens most things at the first use, and closes the answer engine here.

**6. One shape for all errors.** The service raises `NotFoundError`. A handler turns it into HTTP:

```python
@app.exception_handler(AppError)
async def handle_app_error(_request, exc):
    return _error_json(exc.status_code, exc.code, exc.message, exc.details)
```

Every error is `{code, message, details}`. An unknown error becomes 500 with a neutral text. The details go to **our log**, never to the visitor.

**7. Middleware sees every request.** It wraps the whole program like layers of an onion:

```
 CORS ( CSRF ( request id ( router → your function ) ) )
```

Use middleware for things that are true for **all** requests. Use a dependency for things that **some** routes need.

## Level 3: deep

**8. The app factory.** `create_app(settings)` builds a new program each time. Tests make one with test settings, and nothing is shared by accident.

**9. Tests replace parts.** `app.dependency_overrides[current_user] = lambda: test_user` swaps a real dependency for a fake one. The routes do not notice. This is the biggest reward of `Depends`.

**10. Uploads are read in pieces.** [_read_upload](../../kothok/backend/app/modules/sources/router.py) reads small blocks and stops as soon as there are more than 20 MB. `await file.read()` in one go would let one visitor fill the memory.

**11. A WebSocket is a loop, not one answer.** [ws.py](../../kothok/backend/app/modules/conversations/ws.py): check the origin, check the session, `accept()`, then `while True`: receive, answer word by word. CORS does **not** protect WebSockets, so the code compares the `Origin` itself. One bad message sends an error and the loop goes on.

**12. Two kinds of middleware.** `RequestIDMiddleware` is written in plain ASGI: `async def __call__(self, scope, receive, send)`. `CSRFMiddleware` uses the comfortable `BaseHTTPMiddleware`. The comfortable one costs a little more for each request, and has some limits with streaming. For a hot path, plain ASGI is better.

**13. What can still be better in Kothok?** Real code has open points. [queue.py](../../kothok/backend/app/core/queue.py) opens a new Redis connection for every job and closes it again. That is simple and safe for a few uploads. With many jobs, one pool opened in the lifespan would be better. Reading code this way is a skill: not "wrong", but "until when is it good enough?".

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g03 -->

## Practice

- 🟢 In the experiment, call `POST /api/v1/sources` as `red-viewer`. Which code comes, and which function sent it?
- 🟡 Do the second task of lab `fastapi`: write `solve`, the heart of dependency injection, in about ten lines.
- 🔴 Add a dependency `rate_limit` to the experiment: more than 5 requests in 10 seconds with one token give 429. Write a test for it in `test_main.py`.

## Check yourself

<details><summary>Ten routes need the signed-in user. Where is the check written?</summary>

Once, in `current_user`. Each route only says that it depends on it.
</details>
<details><summary>Middleware or dependency for the role check?</summary>

Dependency. Different routes allow different roles, and some routes, like sign-in, need no user at all.
</details>

## Summary

`Depends` brings what a function needs and stops bad requests before it. The lifespan opens and closes shared things. Errors have one shape. Tests can replace every part.
