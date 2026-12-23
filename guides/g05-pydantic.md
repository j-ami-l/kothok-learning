# Guide 5: Pydantic, the guard for data

**For:** you read guide 2 · **Practice:** Kothok's schemas

## What

**Pydantic** checks that data has the shape you described, and changes it into real Python objects. You write a class. Pydantic does the checking.

## Why

Data from outside is never safe: a browser, a file, an environment variable, even an AI model. One rule helps: **check at the border, trust inside.** Then the rest of the code needs no `if` for every field.

## Picture

```
 outside (not trusted)            the border                 inside (trusted)
 {"url": "shop", "x": 1}  ──►  SourceUrlCreate  ──✕──►  422, with the exact place
 {"url": "https://shop.example"} ──►  same class  ──✓──►  a Python object with a real URL
```

## Level 1: zero

**1. A model.**

```python
from pydantic import BaseModel, Field

class SourceIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    pages: int = 0

SourceIn.model_validate({"title": "Menu", "pages": "3"})   # pages becomes the number 3
SourceIn.model_validate({"title": ""})                     # ValidationError
```

**2. In and out.**

| You have | You want | Write |
|---|---|---|
| a dictionary | an object | `SourceIn.model_validate(data)` |
| JSON text | an object | `SourceIn.model_validate_json(text)` |
| an object | a dictionary | `source.model_dump()` |
| an object | JSON text | `source.model_dump_json()` |

**3. Only some values allowed.** `Literal` is a closed list:

```python
SourceStatus = Literal["pending", "processing", "done", "failed"]
```

## Level 2: medium

**4. Different classes for in and out.** Kothok never uses one class for everything:

| Class | Contains | Why separate |
|---|---|---|
| `SourceUrlCreate` | only `url` and `title` | A visitor must not choose the `status` or the `workspace_id` |
| `SourceRead` | what we show | A new secret column does not leak |

**5. Refuse unknown fields.** `model_config = ConfigDict(extra="forbid")`. Without it, a typing mistake like `titel` is silently ignored. With it, the visitor hears about the mistake.

**6. Reusable types.** `Annotated` joins a type with its rules:

```python
Term = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=120),
    BeforeValidator(_clean_text),
]
```

Now every `Term` in the project has the same rules.

**7. A rule over several fields** needs `model_validator(mode="after")`. Kothok uses it to drop repeated spellings from the word list.

## Level 3: deep

**8. The order matters, and Bangla shows why.** `_clean_text` changes the text to NFC **before** the length is checked. NFC can make Bangla text longer. If the length were checked first, a text could pass and then be too long for the database column. One comment in [schemas.py](../../kothok/backend/app/modules/sources/schemas.py) saves the next person from this trap.

**9. Settings are data from outside too.** [config.py](../../kothok/backend/app/core/config.py) uses `BaseSettings`: it reads environment variables and checks them at the start. In production it refuses the default secret. A program that does not start is better than one that runs unsafely.

**10. AI answers are data from outside.** When a model extracts facts, its answer is only text that looks like JSON. Pydantic checks it. If the shape is wrong, the fact is refused, not repaired by guessing ([lesson 20](../lessons/part-4-knowledge/20-facts.md)).

**11. What does it cost?** The checking core is written in Rust and is quick. Still, 1000 rows as models took 10.5 ms, and as ready JSON 1.6 ms ([guide 4](g04-fastapi-speed.md)). So: check at the border, once. Inside, use dataclasses, and do not check the same thing again in every layer.

**12. Strict or friendly?** By default `"3"` becomes `3`. That is friendly for forms and URLs. For money you may want `Field(strict=True)`, so that a text is never quietly taken as a number.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g05 -->

## Practice

- 🟢 In the FastAPI experiment, send a title with 201 letters. Read `loc` and `msg` in the answer.
- 🟡 Open [schemas.py](../../kothok/backend/app/modules/sources/schemas.py). What happens to a variant that is the same as the term, only in capital letters?
- 🔴 Write a model `OpeningHours` with `opens` and `closes` (type `time`). Refuse it when both are equal. What about a shop that closes after midnight?

## Check yourself

<details><summary>Why is workspace_id not a field of SourceUrlCreate?</summary>

It comes from the session, never from the visitor. If it were a field, somebody could write another shop's id into it.
</details>
<details><summary>Pydantic or dataclass?</summary>

Pydantic at the border, where data can be wrong. A dataclass inside, where the data is already checked: it is lighter.
</details>

## Summary

Describe the shape once, and check at the border. Use separate classes for in and out, refuse unknown fields, and treat settings and AI answers as outside data too.
