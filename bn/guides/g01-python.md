# গাইড 1: Kothok-এর জন্য যতটুকু Python লাগে

**কার জন্য:** আপনি variable, `if`, loop আর function জানেন · **অনুশীলন:** lab `fastapi` 🟢, lab `async`

## কী

Kothok-এর backend **আধুনিক Python 3.12**-এ লেখা। যে অংশগুলো প্রথমে অদ্ভুত লাগে, এই গাইড সেগুলো বোঝায়: type hint, decorator, `with`, `yield`, `async`, আর protocol।

## কেন

FastAPI, Pydantic আর SQLAlchemy জাদু নয়। ঠিক এই অংশগুলো দিয়েই এগুলো বানানো। অংশগুলো চিনলে `backend/app`-এর প্রতিটা ফাইল পড়তে পারবেন।

## ছবি

```
 type hints ──► Pydantic checks data, FastAPI reads your function
 decorators ──► @router.get("/sources")
 with / yield ► open something, use it, always close it
 async ───────► wait without blocking others
 Protocol ────► "anything with this shape is fine": real model or fake model
```

## ধাপ 1: শূন্য

**1. Type hint.** কোথায় কী ধরনের মান থাকবে, সেটা বলে।

```python
def total(price: int, count: int = 1) -> int:
    return price * count

title: str | None = None        # text, or nothing
names: list[str] = []           # a list of texts
```

Python নিজে চলার সময় এগুলো দেখে **না**। দেখে অন্য দুজন: চালানোর আগে `mypy`, আর বাইরের তথ্যের জন্য Pydantic।

**2. যে class শুধু তথ্য রাখে।** *Dataclass* একঘেয়ে কোডটা আপনার হয়ে লিখে দেয়।

```python
@dataclass(frozen=True, slots=True)
class ChatMessage:
    role: str
    content: str
```

`frozen` মানে পরে কেউ বদলাতে পারবে না। `slots` মানে memory কম লাগে। প্রোগ্রামের ভেতরে যা চলাচল করে, তার জন্য Kothok এটা ব্যবহার করে।

**3. Error.** `raise NotFoundError("No such source")` function থামিয়ে ওপরে উঠতে থাকে, যতক্ষণ না কেউ ধরে। Kothok-এ একটা জায়গা সব error ধরে HTTP উত্তর বানায়।

## ধাপ 2: মাঝারি

**4. Decorator হলো এমন function, যেটা আপনার function-কে হাতে নেয়।** এই ছোটটা তাকে একটা টেবিলে লেখে:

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

`@get("/health")` চলে ফাইল load হওয়ার সময়, অতিথি আসার সময় নয়। এবার টেবিল জানে `/health`-এর function কোনটা। FastAPI-র router একই কাজ করে, আরও খুঁটিনাটি সহ।

**5. `with` সবসময় বন্ধ করে।** ভেতরে যা-ই ঘটুক, শেষটা চলে:

```python
@asynccontextmanager
async def tenant_session(workspace_id):
    async with factory() as session, session.begin():
        await session.execute(...)      # before: tell the database who we are
        yield session                   # your code runs here
                                        # after: commit, or roll back on an error
```

`yield` function-টাকে ভাগ করে: আগে, বিরতি, পরে। Kothok-এর [tenant_session](../../../kothok/backend/app/core/db.py) এভাবেই চলে।

**6. Generator মান দেয় একটা একটা করে।** Loop-এর ভেতরে `yield` থাকলে পুরো তালিকা বানাতে হয় না। এভাবেই শব্দ stream হয়:

```python
async def words():
    for word in ["Delivery", "costs", "60"]:
        await asyncio.sleep(0.1)
        yield word

async for word in words():
    print(word)
```

## ধাপ 3: গভীর

**7. Protocol: গঠন মিললেই হলো।** ভাষার মডেলকে কী পারতে হবে Kothok সেটা বলে, কোন কোম্পানির তা নয়:

```python
class LLM(Protocol):
    def stream(self, messages, *, max_tokens=512) -> AsyncIterator[TokenChunk]: ...
```

Test-এর `FakeLLM` আর আসল মডেল দুটোই মেলে, অথচ কেউই `LLM` থেকে inherit করে না। তাই test-এ internet বা টাকা লাগে না: [base.py](../../../kothok/backend/app/providers/base.py), [fakes.py](../../../kothok/backend/app/providers/fakes.py)।

**8. `lru_cache` ভাগ করা একটাই object বানায়।**

```python
@lru_cache
def get_settings() -> Settings:
    return Settings()           # runs once, then the same object every time
```

বিপদ: যে test-এর অন্য setting লাগে, তাকে `get_settings.cache_clear()` ডাকতে হয়। দেখুন [conftest.py](../../../kothok/backend/tests/conftest.py)।

**9. একটা thread, একটা তালা (GIL)।** সাধারণ Python-এ একসাথে শুধু একটা thread-এর Python কোড চলে। তাই thread কাজে লাগে **অপেক্ষায়** (ফাইল, network), **হিসাবে** তেমন নয়। ভারী হিসাবের জন্য আলাদা process লাগে। Kothok-এর worker সেই আলাদা process।

**10. Closure.** `require_role("owner")` নতুন একটা function ফেরত দেয়, যেটা `"owner"` মনে রাখে। এভাবে এক function অনেক রকম পাহারাদার বানায় ([গাইড 3](g03-fastapi-in-kothok.md))।

## সাধারণ ভুল

| ভুল | কী হয় | যা করবেন |
|---|---|---|
| `def f(items=[])` | সব call একই তালিকা ভাগ করে | `items: list \| None = None` |
| `await` ছাড়া `answer()` | একটা coroutine পান, কিছুই চলে না | `await answer()` |
| `except Exception: pass` | Error হারিয়ে যায় | ঠিক error-টা ধরুন, বা log করুন |
| `async def`-এ `time.sleep` | সবাই অপেক্ষা করে | `await asyncio.sleep` |

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g01 -->

## অনুশীলন

- 🟢 Lab `fastapi`-র প্রথম কাজ: ধাপ 4-এর decorator নিজে লিখুন।

```bash
python3 practice/check.py fastapi
```

- 🟡 [errors.py](../../../kothok/backend/app/core/errors.py) খুলুন। দশটা ধারণার কোনগুলো সেখানে পান?
- 🔴 `SlowLLM` নামে একটা class লিখুন, যার `stream` method প্রতি শব্দের আগে এক সেকেন্ড অপেক্ষা করে। Inherit না করেও কি protocol-এ মেলে?

## নিজেকে যাচাই করুন

<details><summary>@ দেওয়া লাইনটা কখন চলে?</summary>

Python যখন ফাইল load করে। তাই প্রথম অতিথি আসার আগেই API সব route জানে।
</details>
<details><summary>ভাষার মডেলের জন্য Kothok Protocol ব্যবহার করে কেন?</summary>

Engine একটা গঠনের ওপর নির্ভর করে, কোম্পানির ওপর নয়। মডেল বদলালে, বা test-এ নকল মডেল দিলে, engine বদলাতে হয় না।
</details>

## সারাংশ

Type hint বর্ণনা করে, decorator নাম লেখায়, `with` বন্ধ করে, `yield` থামে, protocol গঠন বলে। বড় library-গুলো এই ছোট অংশ দিয়েই বানানো।
