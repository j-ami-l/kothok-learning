# গাইড 2: শূন্য থেকে FastAPI

**কার জন্য:** আপনি গাইড 1 পড়েছেন · **অনুশীলন:** FastAPI-র experiment, lab `fastapi`

## কী

**FastAPI** হলো API লেখার একটা Python library। আপনি সাধারণ একটা function লেখেন। Request এলে FastAPI সেটা ডাকে, input যাচাই করে, আর ফলটা JSON বানায়।

## কেন

এটা না থাকলে প্রতিটা ঠিকানার জন্য একই একঘেয়ে কোড লিখতে হতো: URL কাটা, JSON পড়া, প্রতিটা ঘর যাচাই, error বার্তা, documentation। আপনার **type hint** থেকেই FastAPI এসব করে।

## ছবি

<!-- viz:g02-path -->

## ধাপ 1: শূন্য

**1. সবচেয়ে ছোট API।**

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health():
    return {"status": "ok"}
```

`app` হলো পুরো প্রোগ্রাম। `@app.get("/health")` মানে: "`/health`-এ GET request এলে এই function চলবে"। Dictionary হয়ে যায় JSON।

**2. চালু করুন।** FastAPI নিজে network শুনতে পারে না। সেটা করে **Uvicorn**:

```bash
uvicorn main:app --reload
```

`main:app` মানে: ফাইল `main.py`, variable `app`। `--reload` থাকলে save করলেই আবার চালু হয়। এটা শুধু নিজের ল্যাপটপে ব্যবহার করুন।

**3. আমাদের experiment চালু করুন।** এই গাইডের সব কিছু এতে আছে। `kothok-learning/experiments` ফোল্ডারে চালান:

```bash
docker run --rm -it --name lab-api -p 127.0.0.1:8300:8300 -v "$PWD/fastapi:/lab:ro" -w /lab kothok-api uvicorn main:app --host 0.0.0.0 --port 8300 --reload
```

http://localhost:8300/docs খুলুন। FastAPI কোড থেকে এই পাতা বানিয়েছে। প্রতিটা ঠিকানা সেখানে চালিয়ে দেখা যায়।

## ধাপ 2: মাঝারি

**4. Input আসে তিন জায়গা থেকে।** FastAPI নাম আর type দেখে:

| কোথায় | উদাহরণ | Function-এ |
|---|---|---|
| Path | `/sources/7` | `source_id: int`, `{source_id}`-এর একই নাম |
| Query | `/sources?limit=5` | `limit: int = 20`, অন্য যেকোনো সরল মান |
| Body | POST-এর JSON | `body: SourceIn`, একটা Pydantic class |

Header, cookie আর ফাইলের জন্য ইশারা লাগে: `Header()`, `Cookie()`, `File()`।

```python
@router.post("/sources", response_model=SourceOut, status_code=201)
async def add_source(body: SourceIn, user: ...):
    ...
```

**5. ভুল input আপনার কোডে পৌঁছায়ই না।** `/api/v1/sources/abc` চাইলে পাবেন status **422**, সাথে ঠিক কোথায় ভুল:

```json
{"detail": [{"loc": ["path", "source_id"], "msg": "Input should be a valid integer...", "input": "abc"}]}
```

**6. Status code বলে কী হয়েছে।**

| Code | মানে | কার সমস্যা? |
|---|---|---|
| 200, 201, 204 | ঠিক আছে, তৈরি হয়েছে, ঠিক আছে আর খালি | কারও না |
| 401 / 403 | আপনি কে? / আপনার অনুমতি নেই | অতিথির |
| 404 / 409 | নেই / কিছুর সাথে সংঘর্ষ | অতিথির |
| 422 | গঠন ভুল | অতিথির |
| 500 | আমাদের প্রোগ্রাম ভেঙেছে | **আমাদের** |

**7. `response_model` হলো বের হওয়ার পথের ছাঁকনি।** আমাদের store প্রতিটা source-এর একটা `secret_key` রাখে। `SourceOut`-এ এই ঘর নেই, তাই সেটা কখনো বের হয় না:

```json
{"id": 1, "title": "Menu", "status": "done"}
```

এটা নিরাপত্তা, সাজসজ্জা নয়। একদিন কেউ টেবিলে গোপন একটা কলাম যোগ করবে, আর API তখনও সেটা পাঠাবে না।

**8. `APIRouter` বড় প্রোগ্রাম গুছিয়ে রাখে।** প্রতিটা অংশের নিজের router, আর `main.py` সেগুলো জোড়া দেয়:

```python
app.include_router(sources_router, prefix="/api/v1")
```

`/api/v1` থাকায় পুরোনো client না ভেঙেই পরে `v2` আনা যায়।

## ধাপ 3: গভীর

**9. প্রোগ্রাম শুরু হওয়ার সময় কী হয়।** FastAPI প্রতিটা function **একবার** পড়ে: নাম, type, default। সে যাচাইয়ের পরিকল্পনা আর OpenAPI দলিল বানায়। Request এলে শুধু তৈরি পরিকল্পনাটা মানে। তাই type hint বাড়লে শুরুর সময় একটু বাড়ে, request-এর সময় প্রায় বাড়ে না।

**10. OpenAPI backend আর frontend-কে জোড়া দেয়।** `/openapi.json` পাতায় প্রতিটা ঠিকানার বর্ণনা থাকে। Kothok-এর frontend তা থেকে TypeScript type বানায়। Backend কোনো ঘরের নাম বদলালে frontend আর compile হয় না। কাস্টমারের আগেই ভুল ধরা পড়ে ([পাঠ 33](../lessons/part-8-customers/33-dashboard.md))।

**11. Route-এর ক্রম গুরুত্বপূর্ণ।** প্রথম যেটা মেলে সেটাই জেতে। `/sources/recent` রাখুন `/sources/{source_id}`-এর **আগে**, নইলে "recent" শব্দটা id হিসেবে পড়া হবে আর 422 আসবে।

## Kothok-এ কোথায়

- প্রোগ্রামটা: [main.py](../../../kothok/backend/app/main.py)
- পুরো একটা router: [sources/router.py](../../../kothok/backend/app/modules/sources/router.py)। প্রতিটা function ছোট: input পড়ো, service ডাকো, ফেরত দাও।
- Production-এ `docs_url=None` দিয়ে `/docs` বন্ধ। অতিথিকে মানচিত্র ধরিয়ে দেওয়ার দরকার নেই।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g02 -->

## অনুশীলন

- 🟢 Experiment-এর `/docs`-এ `GET /api/v1/sources` ডাকুন, আগে token ছাড়া, তারপর `red-owner` দিয়ে।
- 🟡 `POST /api/v1/sources`-এ `{"title": "x", "status": "done"}` পাঠান। মানা করল কেন? `extra="forbid"` খুঁজুন।
- 🔴 Lab `fastapi`-তে নিজের ছোট্ট FastAPI বানান: route-এর টেবিল, dependency, আর app।

```bash
python3 practice/check.py fastapi
```

## নিজেকে যাচাই করুন

<details><summary>FastAPI কীভাবে জানে limit আসে query থেকে আর body আসে JSON থেকে?</summary>

`limit` সরল type আর path-এ নেই, তাই query-র মান। `body` একটা Pydantic class, তাই JSON থেকে পড়া হয়।
</details>
<details><summary>অতিথি ভুল type পাঠাল। আপনার function কি সেটা দেখবে?</summary>

না। FastAPI আগেই 422 দিয়ে মানা করেছে। আপনার function দেখে ব্যবসার নিয়ম, যেমন "এই source-টা আপনার"।
</details>

## সারাংশ

আপনি type সহ একটা function লেখেন। FastAPI ঠিকানা দেখে সেটা খোঁজে, input যাচাই করে, output ছাঁকে, documentation লেখে। Request এনে দেয় Uvicorn।
