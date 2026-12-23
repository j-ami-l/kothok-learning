# Guide 2: FastAPI from zero

**For:** you read guide 1 · **Practice:** the FastAPI experiment, lab `fastapi`

## What

**FastAPI** is a Python library for writing an API. You write a normal function. FastAPI calls it when a request comes, checks the input, and turns the result into JSON.

## Why

Without it you would write the same boring code for every address: cut the URL into pieces, read JSON, check every field, write error messages, write documentation. FastAPI does all this from your **type hints**.

## Picture

<!-- viz:g02-path -->

## Level 1: zero

**1. The smallest API.**

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health():
    return {"status": "ok"}
```

`app` is the whole program. `@app.get("/health")` means: "a GET request for `/health` runs this function". The dictionary becomes JSON.

**2. Start it.** FastAPI cannot listen to the network itself. **Uvicorn** does that:

```bash
uvicorn main:app --reload
```

`main:app` means: file `main.py`, variable `app`. `--reload` starts it again when you save. Only use it on your laptop.

**3. Start our experiment.** It has everything from this guide. Run it in the folder `kothok-learning/experiments`:

```bash
docker run --rm -it --name lab-api -p 127.0.0.1:8300:8300 -v "$PWD/fastapi:/lab:ro" -w /lab kothok-api uvicorn main:app --host 0.0.0.0 --port 8300 --reload
```

Open http://localhost:8300/docs. FastAPI made this page from the code. You can try every address there.

## Level 2: medium

**4. Three places for input.** FastAPI looks at the name and the type:

| Where | Example | In the function |
|---|---|---|
| Path | `/sources/7` | `source_id: int`, the same name as in `{source_id}` |
| Query | `/sources?limit=5` | `limit: int = 20`, any other simple value |
| Body | JSON in a POST | `body: SourceIn`, a Pydantic class |

Headers, cookies and files need a hint: `Header()`, `Cookie()`, `File()`.

```python
@router.post("/sources", response_model=SourceOut, status_code=201)
async def add_source(body: SourceIn, user: ...):
    ...
```

**5. Wrong input never reaches your code.** Ask for `/api/v1/sources/abc` and you get status **422** with the exact place of the mistake:

```json
{"detail": [{"loc": ["path", "source_id"], "msg": "Input should be a valid integer...", "input": "abc"}]}
```

**6. Status codes say what happened.**

| Code | Meaning | Whose problem? |
|---|---|---|
| 200, 201, 204 | Fine, created, fine and empty | nobody's |
| 401 / 403 | Who are you? / You may not | the visitor's |
| 404 / 409 | Not there / Clashes with something | the visitor's |
| 422 | The shape is wrong | the visitor's |
| 500 | Our program broke | **ours** |

**7. `response_model` is a filter for the way out.** Our store keeps a `secret_key` for every source. `SourceOut` has no such field, so it never leaves:

```json
{"id": 1, "title": "Menu", "status": "done"}
```

This is security, not decoration. One day somebody adds a secret column to the table, and the API still does not send it.

**8. `APIRouter` keeps big programs tidy.** Every part has its own router, and `main.py` joins them:

```python
app.include_router(sources_router, prefix="/api/v1")
```

`/api/v1` leaves room for a `v2` later without breaking old clients.

## Level 3: deep

**9. What happens when the program starts.** FastAPI reads each function **once**: names, types, defaults. It builds a checking plan and the OpenAPI document. At request time it only follows the finished plan. So more type hints cost start time, and almost no request time.

**10. OpenAPI joins backend and frontend.** The page `/openapi.json` describes every address. Kothok's frontend turns it into TypeScript types. If the backend renames a field, the frontend no longer compiles. A mistake is found before a customer finds it ([lesson 33](../lessons/part-8-customers/33-dashboard.md)).

**11. The order of routes matters.** The first match wins. Put `/sources/recent` **before** `/sources/{source_id}`, or the word "recent" is read as an id and gives 422.

## In Kothok

- The program: [main.py](../../kothok/backend/app/main.py)
- A full router: [sources/router.py](../../kothok/backend/app/modules/sources/router.py). Every function is short: read the input, call the service, return.
- In production `/docs` is switched off with `docs_url=None`. No need to hand visitors a map.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g02 -->

## Practice

- 🟢 In `/docs` of the experiment, call `GET /api/v1/sources` without a token, then with `red-owner`.
- 🟡 Send `{"title": "x", "status": "done"}` to `POST /api/v1/sources`. Why is it refused? Find `extra="forbid"`.
- 🔴 Build your own tiny FastAPI in lab `fastapi`: the route table, the dependencies, and the app.

```bash
python3 practice/check.py fastapi
```

## Check yourself

<details><summary>How does FastAPI know that limit comes from the query and body from JSON?</summary>

`limit` is a simple type and is not in the path, so it is a query value. `body` is a Pydantic class, so it is read from JSON.
</details>
<details><summary>A visitor sends a wrong type. Should your function check it?</summary>

No. FastAPI already refused it with 422. Your function checks business rules, for example "this source belongs to you".
</details>

## Summary

You write a function with types. FastAPI finds it by address, checks the input, filters the output and writes the documentation. Uvicorn brings the requests.
