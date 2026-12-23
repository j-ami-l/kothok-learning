# পাঠ 11: একটা request-এর পথ

**ফিচার:** F0-4 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 2: শূন্য থেকে FastAPI](../../guides/g02-fastapi-zero.md)

## কী

Backend-এর ভেতর দিয়ে একটা request-এর যাত্রা, এক দরজা থেকে আরেক দরজা।

## কেন

প্রতিটা bug কোনো না কোনো দরজায় থাকে। দরজাগুলো চিনলে জানবেন কোথায় খুঁজতে হবে।

## ছবি

<!-- viz:11 -->

```
 Browser ─► CORS ─► CSRF ─► Request ID ─► Router ─► Dependencies ─► Service ─► tenant_session ─► DB
            from    really   give it a     which     who are you?   business   only this
            our     our       number       function  which role?    rules      workspace
            site?   page?                                │
                                                         └─ 401 / 403 stops here
 any error ─────────────────────────────────► one shape: {code, message, details}
```

## ধাপে ধাপে: "একটা source যোগ করো"

`POST /api/v1/sources/url`, সাথে `{"url": "https://shop.example"}`

1. **CORS**: ব্রাউজার জিজ্ঞেস করে, আমাদের frontend-এর ঠিকানা থেকে API-কে ডাকা যাবে কি না। *CORS = কোন ওয়েবসাইট অন্য ঠিকানার জবাব পড়তে পারবে, তার নিয়ম।*
2. **CSRF**: যে request কিছু বদলায়, তাকে আমাদের পাতা থেকে একটা গোপন কপি আনতে হয় ([পাঠ 14](../part-3-backend/14-auth.md))।
3. **Request ID**: এই request-এর একটা নম্বর, log-এর প্রতিটা লাইনে লেখা থাকে। একবার খুঁজলেই পুরো গল্প।
4. **Router** ([router.py](../../../../kothok/backend/app/modules/sources/router.py)): শুধু HTTP। Input পড়ে আর status code বাছে।
5. **Schema** (Pydantic): গঠন দেখে। ভুল URL হলে আমাদের কোড চলার আগেই 422।
6. **Dependencies**: `require_role("owner", "staff")` user-কে খুঁজে তার ভূমিকা দেখে।
7. **Service** ([service.py](../../../../kothok/backend/app/modules/sources/service.py)): ব্যবসার নিয়ম। HTTP সম্পর্কে কিছুই জানে না।
8. **tenant_session**: এমন একটা transaction, যা শুধু এই workspace দেখে ([পাঠ 13](../part-3-backend/13-tenant-isolation.md))।
9. জবাব একই দরজাগুলো দিয়ে ফিরে যায়।

[main.py](../../../../kothok/backend/app/main.py)-এ middleware-এর লাইনগুলো উল্টো মনে হয়: **যেটা শেষে যোগ হয়, সেটা আগে চলে**।

## Router আর service আলাদা কেন

```
 HTTP router ───┐
 Worker job ────┼──► service: create_source(...)
 Test ──────────┘
```

নিয়মটা একবার লেখা, তিনভাবে ব্যবহার।

## ফোল্ডার ফিচার ধরে, ধরন ধরে নয়

```
 modules/sources/   router.py  service.py  models.py  schemas.py  jobs.py
 modules/agents/    router.py  service.py  models.py  schemas.py
```

Source-এর সব কিছু এক জায়গায়, তাই A আর B খুব কমই একই ফাইল ছোঁয়। একটা module আরেকটার **service** ডাকতে পারে, কিন্তু তার টেবিল কখনো সরাসরি পড়ে না। একে বলে **modular monolith**: একটাই প্রোগ্রাম, ভেতরে কড়া আলাদা ঘর ([ADR-0008](../../../../kothok/docs/03-decisions/adr/0008-modular-monolith-domain-modules.md))। তিনজনের দলের জন্য microservice মানে বাড়তি network call আর অনেকগুলো deployment।

## Setting আর error

- [config.py](../../../../kothok/backend/app/core/config.py) environment variable একবার পড়ে যাচাই করে। Production-এ default secret থাকলে এটা **চালু হতেই রাজি হয় না**। অনিরাপদভাবে চলার চেয়ে শুরুতেই থেমে যাওয়া ভালো।
- [errors.py](../../../../kothok/backend/app/core/errors.py) সব error-কে একই গঠন দেয়, তাই frontend-এর একভাবেই দেখালে চলে।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-11 -->

## অনুশীলন

mini-kothok-এ:

- 🟢 <http://localhost:8100/docs> খুলুন। FastAPI কোড থেকে নিজেই এই পাতা লিখেছে। `POST /sources` আর তার গঠন খুঁজুন।
- 🟡 ভুল body পাঠিয়ে 422-টা পড়ুন: `curl -b /tmp/jar localhost:8100/sources -H 'content-type: application/json' -d '{}'` (cookie বানাবেন পাঠ 02-এর মতো)।
- 🔴 `app/main.py`-তে `GET /sources/{source_id}` যোগ করুন। না থাকলে 404 দিন। তারপর *অন্য* দোকানের id দিয়ে পরীক্ষা করুন। আলাদা রাখার জন্য আপনাকে কি কোনো কোড লিখতে হলো?

## নিজেকে যাচাই করুন

<details><summary>Service কেন "status 404" ফেরত দেয় না?</summary>

Worker-এর job-ও এটাকে ডাকে, আর job-এর কোনো status code নেই। Service নাম সহ একটা error তোলে; বাইরের স্তর সেটাকে HTTP বানায়।
</details>

## সারাংশ

একটা request পার হয় দরজার পর দরজা: সাইট, পাতা, নম্বর, গঠন, পরিচয়, নিয়ম, তথ্য। প্রতিটা দরজার একটাই কাজ। Router HTTP বোঝে; service ব্যবসা বোঝে।

**শূন্য থেকে গভীরে:** [গাইড 2: শূন্য থেকে FastAPI](../../guides/g02-fastapi-zero.md) · [গাইড 3: Kothok যেভাবে FastAPI ব্যবহার করে](../../guides/g03-fastapi-in-kothok.md) · [গাইড 5: Pydantic, তথ্যের পাহারাদার](../../guides/g05-pydantic.md)
