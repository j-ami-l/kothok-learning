# গাইড 3: Kothok যেভাবে FastAPI ব্যবহার করে

**কার জন্য:** আপনি গাইড 2 পড়েছেন · **অনুশীলন:** FastAPI-র experiment, lab `fastapi` 🟡

## কী

আসল প্রোগ্রামে শুধু route যথেষ্ট নয়: কে জিজ্ঞেস করছে, কোন ভূমিকা, database কোথায়, error হলে কী হবে। FastAPI-র উত্তর **dependency injection**: আপনার function বলে তার কী লাগবে, আর FastAPI সেটা এনে দেয়।

## কেন

একজন সার্জনের কথা ভাবুন। সে বলে "scalpel", ভাঁড়ার ঘরে দৌড়ায় না। প্রতিটা route নিজের জিনিস নিজে আনলে, একবার ভূমিকা যাচাই ভুলে গেলেই দরজা সবার জন্য খুলে যেত।

## ছবি

<!-- viz:g03-deps -->

## ধাপ 1: শূন্য

**1. `Depends` মানে "আগে এটা চালাও, ফলটা আমাকে দাও"।**

```python
async def current_user(x_token: Annotated[str | None, Header()] = None) -> User:
    if x_token not in USERS:
        raise AppError(401, "unauthorized", "Who are you?")
    return USERS[x_token]

@router.get("/sources")
async def list_sources(user: Annotated[User, Depends(current_user)]):
    ...
```

`current_user` error দিলে `list_sources` চলেই না। পাহারাদার দাঁড়ায় দরজার **আগে**।

**2. লেখার দুই উপায়।** Kothok লেখে `user: User = Depends(current_user)`। নতুন উপায় `Annotated[User, Depends(current_user)]`। দুটোর কাজ একই।

## ধাপ 2: মাঝারি

**3. Dependency-রও dependency থাকতে পারে।** Kothok-এ একটা শিকল আছে:

```
 get_settings ─► current_user ─► current_workspace_user ─► require_role("owner", "staff") ─► your function
   settings       401 if not       403 if no workspace        403 if the wrong role
                  signed in
```

এক request-এ প্রতিটা **একবার** চলে, পাঁচজনের লাগলেও। Request শেষ হওয়া পর্যন্ত FastAPI ফলটা মনে রাখে।

**4. যে পাহারাদারকে setting দেওয়া যায়।** `require_role("owner")` এমন function, যেটা একজন পাহারাদার **বানায়**:

```python
def require_role(*allowed_roles):
    async def _check(user = Depends(current_workspace_user)):
        if user.role not in allowed_roles:
            raise ForbiddenError("Insufficient role for this action")
        return user
    return _check
```

**5. Lifespan: একবার খোলা, একবার বন্ধ।** যা খুলতে সময় লাগে, সেটা প্রোগ্রামের সমান দিন বাঁচে:

```python
@asynccontextmanager
async def lifespan(app):
    app.state.queue = await create_pool(...)   # at the start
    yield                                      # the program serves requests
    await app.state.queue.aclose()             # at the end
```

mini-kothok এখানে তার database pool আর queue খোলে। Kothok বেশিরভাগ জিনিস প্রথম ব্যবহারের সময় খোলে, আর answer engine এখানে বন্ধ করে।

**6. সব error-এর গঠন এক।** Service দেয় `NotFoundError`। একটা handler সেটাকে HTTP বানায়:

```python
@app.exception_handler(AppError)
async def handle_app_error(_request, exc):
    return _error_json(exc.status_code, exc.code, exc.message, exc.details)
```

প্রতিটা error `{code, message, details}`। অচেনা error হয় 500, নিরীহ একটা লেখা সহ। খুঁটিনাটি যায় **আমাদের log-এ**, অতিথির কাছে কখনো নয়।

**7. Middleware প্রতিটা request দেখে।** এটা পেঁয়াজের খোসার মতো পুরো প্রোগ্রামকে ঘিরে রাখে:

```
 CORS ( CSRF ( request id ( router → your function ) ) )
```

যা **সব** request-এর জন্য সত্যি, তার জন্য middleware। যা **কিছু** route-এর লাগে, তার জন্য dependency।

## ধাপ 3: গভীর

**8. App factory.** `create_app(settings)` প্রতিবার নতুন প্রোগ্রাম বানায়। Test নিজের setting দিয়ে একটা বানায়, ভুল করে কিছু ভাগ হয় না।

**9. Test অংশ বদলে দেয়।** `app.dependency_overrides[current_user] = lambda: test_user` আসল dependency-র জায়গায় নকলটা বসায়। Route টেরও পায় না। `Depends`-এর সবচেয়ে বড় পুরস্কার এটাই।

**10. Upload পড়া হয় টুকরো টুকরো করে।** [_read_upload](../../../kothok/backend/app/modules/sources/router.py) ছোট ছোট অংশ পড়ে, আর 20 MB পেরোলেই থামে। একবারে `await file.read()` করলে একজন অতিথিই memory ভরে ফেলতে পারত।

**11. WebSocket একটা loop, একটা উত্তর নয়।** [ws.py](../../../kothok/backend/app/modules/conversations/ws.py): origin দেখো, session দেখো, `accept()`, তারপর `while True`: নাও, শব্দে শব্দে উত্তর দাও। CORS WebSocket-কে পাহারা দেয় **না**, তাই কোড নিজেই `Origin` মেলায়। একটা খারাপ বার্তায় error যায়, loop চলতেই থাকে।

**12. দুই রকম middleware।** `RequestIDMiddleware` সরাসরি ASGI-তে লেখা: `async def __call__(self, scope, receive, send)`। `CSRFMiddleware` আরামদায়ক `BaseHTTPMiddleware` ব্যবহার করে। আরামেরটা প্রতি request-এ একটু বেশি সময় নেয়, আর streaming-এ কিছু সীমা আছে। ব্যস্ত পথের জন্য সরাসরি ASGI ভালো।

**13. Kothok-এ আর কী ভালো করা যায়?** আসল কোডে খোলা জায়গা থাকে। [queue.py](../../../kothok/backend/app/core/queue.py) প্রতিটা job-এর জন্য নতুন Redis connection খোলে, আবার বন্ধ করে। অল্প upload-এর জন্য এটা সরল আর নিরাপদ। Job অনেক হলে lifespan-এ খোলা একটা pool ভালো হবে। এভাবে কোড পড়া একটা দক্ষতা: "ভুল" নয়, বরং "কতদিন পর্যন্ত এটা যথেষ্ট?"।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g03 -->

## অনুশীলন

- 🟢 Experiment-এ `red-viewer` হয়ে `POST /api/v1/sources` ডাকুন। কোন code আসে, আর কোন function সেটা পাঠাল?
- 🟡 Lab `fastapi`-র দ্বিতীয় কাজ: `solve` লিখুন, dependency injection-এর হৃৎপিণ্ড, দশ লাইনের মতো।
- 🔴 Experiment-এ `rate_limit` নামে একটা dependency যোগ করুন: এক token-এ 10 সেকেন্ডে 5টার বেশি request হলে 429। `test_main.py`-তে তার test লিখুন।

## নিজেকে যাচাই করুন

<details><summary>দশটা route-এর সাইন ইন করা user লাগে। যাচাইটা কোথায় লেখা?</summary>

একবার, `current_user`-এ। প্রতিটা route শুধু বলে সে এটার ওপর নির্ভর করে।
</details>
<details><summary>ভূমিকা যাচাই কি middleware-এ, না dependency-তে?</summary>

Dependency-তে। আলাদা route আলাদা ভূমিকা চায়, আর সাইন ইনের মতো কিছু route-এর কোনো user-ই লাগে না।
</details>

## সারাংশ

`Depends` function-এর যা লাগে এনে দেয়, আর খারাপ request আগেই থামায়। Lifespan ভাগ করা জিনিস খোলে আর বন্ধ করে। Error-এর গঠন এক। Test প্রতিটা অংশ বদলাতে পারে।
