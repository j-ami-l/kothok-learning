# গাইড 5: Pydantic, তথ্যের পাহারাদার

**কার জন্য:** আপনি গাইড 2 পড়েছেন · **অনুশীলন:** Kothok-এর schema

## কী

**Pydantic** দেখে তথ্যের গঠন আপনার বর্ণনার মতো কি না, আর সেটাকে আসল Python object বানায়। আপনি একটা class লেখেন। যাচাই করে Pydantic।

## কেন

বাইরের তথ্য কখনোই নিরাপদ নয়: ব্রাউজার, ফাইল, environment variable, এমনকি AI মডেল। একটা নিয়ম কাজে দেয়: **সীমানায় যাচাই, ভেতরে বিশ্বাস।** তাহলে বাকি কোডে প্রতিটা ঘরের জন্য `if` লাগে না।

## ছবি

```
 outside (not trusted)            the border                 inside (trusted)
 {"url": "shop", "x": 1}  ──►  SourceUrlCreate  ──✕──►  422, with the exact place
 {"url": "https://shop.example"} ──►  same class  ──✓──►  a Python object with a real URL
```

## ধাপ 1: শূন্য

**1. একটা model।**

```python
from pydantic import BaseModel, Field

class SourceIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    pages: int = 0

SourceIn.model_validate({"title": "Menu", "pages": "3"})   # pages becomes the number 3
SourceIn.model_validate({"title": ""})                     # ValidationError
```

**2. ভেতরে আর বাইরে।**

| আপনার আছে | আপনি চান | লিখুন |
|---|---|---|
| dictionary | object | `SourceIn.model_validate(data)` |
| JSON লেখা | object | `SourceIn.model_validate_json(text)` |
| object | dictionary | `source.model_dump()` |
| object | JSON লেখা | `source.model_dump_json()` |

**3. শুধু কয়েকটা মান চলবে।** `Literal` একটা বন্ধ তালিকা:

```python
SourceStatus = Literal["pending", "processing", "done", "failed"]
```

## ধাপ 2: মাঝারি

**4. ঢোকা আর বের হওয়ার আলাদা class।** Kothok কখনো এক class দিয়ে সব করে না:

| Class | কী থাকে | কেন আলাদা |
|---|---|---|
| `SourceUrlCreate` | শুধু `url` আর `title` | অতিথি যেন `status` বা `workspace_id` বাছতে না পারে |
| `SourceRead` | আমরা যা দেখাই | নতুন গোপন কলাম ফাঁস হয় না |

**5. অচেনা ঘর মানা করুন।** `model_config = ConfigDict(extra="forbid")`। এটা না থাকলে `titel`-এর মতো বানান ভুল চুপচাপ বাদ যায়। থাকলে অতিথি ভুলটা জানতে পারে।

**6. বারবার ব্যবহারের type।** `Annotated` type-এর সাথে তার নিয়ম জোড়া দেয়:

```python
Term = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=120),
    BeforeValidator(_clean_text),
]
```

এবার প্রজেক্টের প্রতিটা `Term`-এর নিয়ম এক।

**7. কয়েকটা ঘর মিলিয়ে নিয়ম** করতে লাগে `model_validator(mode="after")`। Kothok এটা দিয়ে শব্দের তালিকা থেকে একই বানান বারবার থাকলে বাদ দেয়।

## ধাপ 3: গভীর

**8. ক্রম গুরুত্বপূর্ণ, বাংলা সেটা দেখায়।** `_clean_text` দৈর্ঘ্য দেখার **আগে** লেখাকে NFC বানায়। NFC-তে বাংলা লেখা লম্বা হতে পারে। আগে দৈর্ঘ্য দেখলে একটা লেখা পাস করত, তারপর database-এর কলামে আঁটত না। [schemas.py](../../../kothok/backend/app/modules/sources/schemas.py)-এর একটা comment পরের মানুষকে এই ফাঁদ থেকে বাঁচায়।

**9. Setting-ও বাইরের তথ্য।** [config.py](../../../kothok/backend/app/core/config.py) ব্যবহার করে `BaseSettings`: শুরুতেই environment variable পড়ে আর যাচাই করে। Production-এ default গোপন মান মানা করে। যে প্রোগ্রাম চালুই হয় না, সেটা অনিরাপদভাবে চলা প্রোগ্রামের চেয়ে ভালো।

**10. AI-এর উত্তরও বাইরের তথ্য।** মডেল যখন fact বের করে, তার উত্তর শুধু JSON-এর মতো দেখতে একটা লেখা। Pydantic সেটা যাচাই করে। গঠন ভুল হলে fact মানা হয়, আন্দাজে মেরামত নয় ([পাঠ 20](../lessons/part-4-knowledge/20-facts.md))।

**11. দাম কত?** যাচাইয়ের মূল অংশ Rust-এ লেখা, দ্রুত। তবু 1000 সারি model হিসেবে নিল 10.5 ms, তৈরি JSON হিসেবে 1.6 ms ([গাইড 4](g04-fastapi-speed.md))। তাই: সীমানায় একবার যাচাই। ভেতরে dataclass, আর প্রতি স্তরে একই জিনিস আবার যাচাই নয়।

**12. কড়া না নরম?** এমনিতে `"3"` হয়ে যায় `3`। Form আর URL-এর জন্য এটা ভালো। টাকার জন্য হয়তো `Field(strict=True)` চাইবেন, যাতে লেখা কখনো চুপচাপ সংখ্যা না হয়।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g05 -->

## অনুশীলন

- 🟢 FastAPI-র experiment-এ 201 অক্ষরের title পাঠান। উত্তরে `loc` আর `msg` পড়ুন।
- 🟡 [schemas.py](../../../kothok/backend/app/modules/sources/schemas.py) খুলুন। কোনো variant যদি term-এর মতোই হয়, শুধু বড় হাতের অক্ষরে, তার কী হয়?
- 🔴 `OpeningHours` নামে একটা model লিখুন, `opens` আর `closes` সহ (type `time`)। দুটো সমান হলে মানা করুন। যে দোকান মাঝরাতের পরে বন্ধ হয়, তার কী হবে?

## নিজেকে যাচাই করুন

<details><summary>SourceUrlCreate-এ workspace_id নেই কেন?</summary>

সেটা আসে session থেকে, অতিথির কাছ থেকে কখনো নয়। ঘর থাকলে কেউ অন্য দোকানের id লিখে দিতে পারত।
</details>
<details><summary>Pydantic না dataclass?</summary>

সীমানায় Pydantic, যেখানে তথ্য ভুল হতে পারে। ভেতরে dataclass, যেখানে তথ্য আগেই যাচাই করা: এটা হালকা।
</details>

## সারাংশ

গঠন একবার বর্ণনা করুন, সীমানায় যাচাই করুন। ঢোকা আর বের হওয়ার আলাদা class রাখুন, অচেনা ঘর মানা করুন, setting আর AI-এর উত্তরকেও বাইরের তথ্য ধরুন।
