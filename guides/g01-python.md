# Guide 1: The Python you need for Kothok

**For:** you know variables, `if`, loops and functions · **Practice:** lab `fastapi` 🟢, lab `async`

## What

Kothok's backend is written in **modern Python 3.12**. This guide explains the parts that look strange at first: type hints, decorators, `with`, `yield`, `async`, and protocols.

## Why

FastAPI, Pydantic and SQLAlchemy are not magic. They are built from exactly these parts. If you know the parts, you can read every file in `backend/app`.

## Picture

```
 type hints ──► Pydantic checks data, FastAPI reads your function
 decorators ──► @router.get("/sources")
 with / yield ► open something, use it, always close it
 async ───────► wait without blocking others
 Protocol ────► "anything with this shape is fine": real model or fake model
```

## Level 1: zero

**1. Type hints.** They say what kind of value belongs here.

```python
def total(price: int, count: int = 1) -> int:
    return price * count

title: str | None = None        # text, or nothing
names: list[str] = []           # a list of texts
```

Python itself does **not** check them while running. Two others do: `mypy` before you run, and Pydantic for data from outside.

**2. Classes that only hold data.** A *dataclass* writes the boring code for you.

```python
@dataclass(frozen=True, slots=True)
class ChatMessage:
    role: str
    content: str
```

`frozen` means nobody can change it later. `slots` makes it smaller in memory. Kothok uses this for things that travel inside the program.

**3. Errors.** `raise NotFoundError("No such source")` stops the function and goes up until somebody catches it. In Kothok one place catches them all and makes an HTTP answer.

## Level 2: medium

**4. A decorator is a function that receives your function.** This tiny one writes it into a table:

```python
table = {}

def get(path):
    def save(func):
        table[path] = func      # remember it
        return func             # give it back unchanged
    return save

@get("/health")
def health():
    return "ok"
```

`@get("/health")` runs when the file is loaded, not when a visitor comes. Now the table knows which function belongs to `/health`. FastAPI's router does the same, with more details.

**5. `with` always closes.** Whatever happens inside, the end runs:

```python
@asynccontextmanager
async def tenant_session(workspace_id):
    async with factory() as session, session.begin():
        await session.execute(...)      # before: tell the database who we are
        yield session                   # your code runs here
                                        # after: commit, or roll back on an error
```

`yield` splits the function: before, pause, after. Kothok's [tenant_session](../../kothok/backend/app/core/db.py) works like this.

**6. Generators give values one by one.** A function with `yield` in a loop does not build the whole list. This is how words are streamed:

```python
async def words():
    for word in ["Delivery", "costs", "60"]:
        await asyncio.sleep(0.1)
        yield word

async for word in words():
    print(word)
```

## Level 3: deep

**7. Protocol: the shape is enough.** Kothok says what a language model must be able to do, not which company makes it:

```python
class LLM(Protocol):
    def stream(self, messages, *, max_tokens=512) -> AsyncIterator[TokenChunk]: ...
```

`FakeLLM` in the tests and a real model both fit, and neither one inherits from `LLM`. So tests need no internet and no money: [base.py](../../kothok/backend/app/providers/base.py), [fakes.py](../../kothok/backend/app/providers/fakes.py).

**8. `lru_cache` makes one shared object.**

```python
@lru_cache
def get_settings() -> Settings:
    return Settings()           # runs once, then the same object every time
```

The danger: tests that need other settings must call `get_settings.cache_clear()`. See [conftest.py](../../kothok/backend/tests/conftest.py).

**9. One thread, one lock (the GIL).** Normal Python runs only one thread's Python code at a time. So threads help when you **wait** (files, network), and little when you **calculate**. For heavy calculation you need another process. Kothok's worker is that other process.

**10. Closures.** `require_role("owner")` returns a new function that remembers `"owner"`. That is how one function makes many different guards ([guide 3](g03-fastapi-in-kothok.md)).

## Common mistakes

| Mistake | What happens | Do this |
|---|---|---|
| `def f(items=[])` | All calls share one list | `items: list \| None = None` |
| `answer()` without `await` | You get a coroutine, nothing runs | `await answer()` |
| `except Exception: pass` | The error disappears | Catch the exact error, or log it |
| `time.sleep` in `async def` | Everybody waits | `await asyncio.sleep` |

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g01 -->

## Practice

- 🟢 Do the first task of lab `fastapi`: write the decorator from step 4 yourself.

```bash
python3 practice/check.py fastapi
```

- 🟡 Open [errors.py](../../kothok/backend/app/core/errors.py). Which of the ten ideas do you find there?
- 🔴 Write a class `SlowLLM` with a `stream` method that waits one second before each word. Does it fit the protocol without inheriting from it?

## Check yourself

<details><summary>When does the line with the @ run?</summary>

When Python loads the file. That is why an API knows all its routes before the first visitor comes.
</details>
<details><summary>Why does Kothok use a Protocol for the language model?</summary>

The engine depends on a shape, not on a company. Changing the model, or using a fake one in tests, needs no change in the engine.
</details>

## Summary

Type hints describe, decorators register, `with` closes, `yield` pauses, protocols describe a shape. The big libraries are built from these small parts.
