# গাইড 7: SQLAlchemy, asyncpg আর Alembic

**কার জন্য:** আপনি গাইড 6 পড়েছেন · **অনুশীলন:** Kothok-এর `db.py`, mini-kothok

## কী

Python আর PostgreSQL-এর মাঝে তিনটা টুল আছে:

| টুল | কাজ |
|---|---|
| **asyncpg** | Driver: network দিয়ে PostgreSQL-এর ভাষায় কথা বলে |
| **SQLAlchemy** | ORM: টেবিল হয় Python class, সারি হয় object |
| **Alembic** | টেবিল বদলায় ধাপে ধাপে, সব জায়গায় একই ক্রমে |

*ORM* মানে Object-Relational Mapper: এটা object আর সারির মধ্যে অনুবাদ করে।

## কেন

Python-এর ভেতরে লেখা হিসেবে SQL রাখলে দুটো বিপদ: টাইপের ভুল যা কেউ দেখে না, আর **SQL injection**, যেখানে অতিথির লেখা কমান্ডের অংশ হয়ে যায়। ORM নিজে SQL বানায় আর মানগুলো আলাদা রাখে।

## ছবি

<!-- viz:g07-session -->

## ধাপ 1: শূন্য

**1. একটা টেবিল মানে একটা class।**

```python
class Source(TenantMixin, Base):
    __tablename__ = "source"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid7)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    url: Mapped[str | None] = mapped_column(String(2000), nullable=True)
```

`TenantMixin` এনে দেয় `workspace_id`, `created_at` আর `updated_at`, তাই কোনো টেবিল এগুলো ভুলতে পারে না।

**2. প্রশ্ন বানানো হয় টুকরো জোড়া দিয়ে।**

```python
stmt = select(Source).order_by(Source.created_at.desc())
if status is not None:
    stmt = stmt.where(Source.status == status)
rows = (await session.execute(stmt)).scalars().all()
```

`execute`-এর আগে কিছুই জিজ্ঞেস করা হয় না। `status`-এর মান SQL থেকে **আলাদা** যায়, তাই সেটা কখনো কমান্ড হতে পারে না।

## ধাপ 2: মাঝারি

**3. Session হলো বাজারের ঝুড়ি।**

| ধাপ | কী হয় |
|---|---|
| `session.add(row)` | ঝুড়িতে রাখুন। এখনও কোনো SQL নেই |
| `await session.flush()` | SQL পাঠান। অন্যরা এখনও দেখতে পায় না |
| `commit` | এবার সবার জন্য সত্যি |
| `rollback` | ঝুড়ি খালি করুন, যেন কিছুই হয়নি |

Kothok-এ কেউ `commit` লেখে না। `tenant_session`-এর ভেতরের `session.begin()` block শেষে commit করে, আর error হলে rollback করে।

**4. Pool connection ধার দেয়।** Connection খোলা ধীর কাজ। তাই SQLAlchemy কয়েকটা খোলা রাখে: 5টা সবসময়, দরকারে আরও 10টা। [গভীরে 2](../deep-dives/d2-many-people-at-once.md)-এর **15** সংখ্যাটা এখান থেকেই। 16 নম্বর request অপেক্ষা করে। `pool_pre_ping=True` আগে জিজ্ঞেস করে "বেঁচে আছ?": ছোট একটা যাত্রা বেশি, কিন্তু restart-এর পরে ভাঙা connection পড়ে না।

**5. N+1 লুকিয়ে থাকে ORM-এর ভেতরে।** `source.pages` দেখতে সাধারণ একটা ঘর। কিন্তু এটা প্রতিটা source-এর জন্য নতুন query চালাতে পারে। Async SQLAlchemy-তে এতে error-ই আসে (`MissingGreenlet`), কারণ লুকানো অপেক্ষার অনুমতি নেই। খোলাখুলি বলুন:

```python
select(Source).options(selectinload(Source.pages))   # two queries, not 101
```

**6. `expire_on_commit=False`.** এমনিতে commit-এর পরে object "পুরোনো" হয়ে যায়, আর কোনো ঘর দেখতে গেলেই আবার database-কে জিজ্ঞেস করে। Async কোডে সেটা হতো লুকানো query। তাই Kothok এটা বন্ধ রাখে।

## ধাপ 3: গভীর

**7. প্রতি request-এ session, প্রতি প্রোগ্রামে engine।** Pool সহ engine বানানো হয় একবার। Session বানানো হয় প্রতিটা কাজের জন্য, আর একসাথে চলা দুটো task কখনো তা ভাগ করে না। পাশাপাশি দুটো search চাইলে দুটো session লাগে।

**8. `set_config` আর pool-এর connection।** `tenant_session` PostgreSQL-কে workspace জানায় `set_config('app.workspace_id', ..., true)` দিয়ে। শেষের `true` মানে: শুধু এই transaction-এর জন্য। তারপর connection pool-এ ফেরে। `true` না থাকলে পরের request এমন connection পেতে পারত, যাতে তখনও **অন্য দোকানের** id আছে। ছোট একটা শব্দ সব tenant-কে বাঁচায়।

**9. ORM না হাতে লেখা SQL?** Kothok দুটোই ব্যবহার করে ([ADR-0009](../../../kothok/docs/03-decisions/adr/0009-fastapi-sqlalchemy-raw-sql-hot-path.md))।

| ব্যবহার করুন | কিসের জন্য | কেন |
|---|---|---|
| ORM | সাধারণ তৈরি, পড়া, বদল, মোছা | ছোট আর নিরাপদ |
| হাতে লেখা SQL, `:parameters` সহ | hybrid search | window function আর plan-এর ওপর পুরো নিয়ন্ত্রণ |

**10. Alembic মেলায়, সিদ্ধান্ত আপনার।** `alembic revision --autogenerate` class আর টেবিল মিলিয়ে একটা ফাইল লেখে। সবসময় সেটা পড়ুন: কলামের নাম বদলালে সে দেখে "একটা মোছো, একটা যোগ করো", আর তথ্য হারিয়ে যেত।

**11. আগে বাড়ান, পরে কমান।** Deployment-এর সময় কিছুক্ষণ পুরোনো আর নতুন কোড একসাথে চলে। তাই কলামের নাম ধাপে ধাপে বদলান:

```
 1 add the new column ─► 2 code writes both ─► 3 copy old rows ─► 4 code reads the new one ─► 5 drop the old one
```

**12. প্রতি event loop-এ একটা engine।** Async engine যে loop-এ প্রথম ব্যবহার হয়, সেটারই থাকে। তাই Kothok-এর test প্রতিটার পরে `dispose()` আর `cache_clear()` ডাকে ([conftest.py](../../../kothok/backend/tests/conftest.py))।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g07 -->

## অনুশীলন

- 🟢 [db.py](../../../kothok/backend/app/core/db.py) ওপর থেকে নিচে পড়ুন। Engine, session factory, আর `true` শব্দটা খুঁজুন।
- 🟡 [service.py](../../../kothok/backend/app/modules/sources/service.py)-এর `list_sources`-এ database-এ কয়বার যাওয়া হয় গুনুন: ping, begin, set_config, select, commit। কোনগুলো বাঁচানো যেত, আর কী হারাতেন?
- 🔴 mini-kothok-এ `mini-kothok/migrations`-এর নতুন ফাইল দিয়ে `source`-এ `note` নামে একটা কলাম যোগ করুন। তারপর লিখুন, চালু কোড না ভেঙে সেটা আবার কীভাবে সরাবেন।

## নিজেকে যাচাই করুন

<details><summary>flush না commit: অন্য user কখন সারিটা দেখতে পায়?</summary>

শুধু commit-এর পরে। Flush SQL পাঠায়, কিন্তু সেটা আপনার transaction-এর ভেতরেই থাকে।
</details>
<details><summary>text("... WHERE title = :t") SQL injection থামায়, f-string থামায় না কেন?</summary>

`:t` দিলে মান আলাদা যায়, কখনো SQL হিসেবে পড়া হয় না। f-string অতিথির লেখা কমান্ডের সাথে মিশিয়ে দেয়।
</details>

## সারাংশ

টেবিলের জন্য class, প্রতিটা কাজের জন্য session, প্রোগ্রামের জন্য একটা pool। কী আনবেন খোলাখুলি বলুন। Workspace রাখুন transaction-এর ভেতরে। চালানোর আগে প্রতিটা migration পড়ুন।
