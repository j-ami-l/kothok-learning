# পাঠ 21: অনুমোদন আর knowledge release

**ফিচার:** F3-4 থেকে F3-6 · 📐 ডিজাইন থেকে শেখানো

## কী

মানুষের অনুমোদনের আগে কিছুই কাস্টমারের কাছে যায় না। অনুমোদিত তথ্য জমা থাকে নম্বর দেওয়া সেটে, যার নাম **knowledge release**।

## কেন

ভাবুন তো:

```
 Monday    agent tested with "60 taka"   score 96   live
 Tuesday   owner approves "70 taka"
 Question: what does the live agent say on Tuesday?
```

সে সাথে সাথে 70 বললে কাস্টমার এমন কিছু পাচ্ছে যার **কখনো পরীক্ষা হয়নি**। হয়তো নতুন লেখাটা অন্য কোনো উত্তর নষ্ট করেছে। 96 score-টা এখন মিথ্যা।

> **যে জ্ঞানের পরীক্ষা হয়েছে, ঠিক সেটাই চালু থাকতে হবে।**

## ছবি

<!-- viz:21 -->

```
 release:          1        2        3        4
 fee = 60          ├────────┤                         from 1, to 3
 fee = 70                            ├──────────►     from 3, no end
 return = 7 days   ├────────────────────────────►     from 1, no end

 agent v1 (live)      reads release 2  ─► 60
 agent v2 (testing)   reads release 3  ─► 70
```

## ধাপে ধাপে

**1. Status।** প্রতিটা chunk আর fact হয় `pending`, `approved` অথবা `rejected`। Search শুধু অনুমোদিতগুলো ব্যবহার করে। কে, কখন অনুমোদন দিয়েছে সেটাও জমা থাকে।

**2. Release শুধু একটা সংখ্যা**, প্রতিটা workspace-এর জন্য। বদল অনুমোদন পেলে সেটা বাড়ে।

**3. কোনো মান কখনো জায়গায় বসে বদলাবেন না।** পুরোনো সারি শেষ করুন, নতুন সারি যোগ করুন। Release R-এ একটা সারি চালু কি না, একটাই নিয়ম সেটা ঠিক করে:

```sql
release_from <= R AND (release_to IS NULL OR release_to > R)
```

নিজেকে পরীক্ষা করুন: "from 1, to 3" সারিটা 1 আর 2-তে চালু, 3-এ **নয়**।

**4. প্রতিটা agent version একটা release-এর সাথে বাঁধা** ([পাঠ 25](../part-5-answers/25-agent-builder.md))। Version publish করলে জ্ঞানও বদলায়। পুরোনো version-এ ফিরলে পুরোনো জ্ঞানও ফেরে।

**5. মুছে ফেলা আলাদা ব্যাপার।** মালিক কোনো source মুছলে সেটা সাথে সাথে **সব** release থেকে চলে যায়, চালুটা থেকেও। হয়তো সেটা গোপন ছিল। নতুন version তৈরি না হওয়া পর্যন্ত agent তখন বলে "নিশ্চিত নই"।

## এখানেই চেষ্টা করুন

<!-- viz:21-releases -->

## প্রতিটা version-এর জন্য সব কপি করি না কেন?

সহজ হতো, কিন্তু একটা শব্দ বদলালেই হাজার হাজার chunk কপি আর নতুন করে index করতে হতো। প্রতি সারিতে দুটো সংখ্যার খরচ প্রায় কিছুই না ([ADR-0026](../../../../kothok/docs/03-decisions/adr/0026-versioned-approved-knowledge.md))। দাম: প্রতিটা query-তে ছাঁকনিটা লাগে, আর ঠিক করা দাম কাস্টমারের কাছে পৌঁছায় আবার পরীক্ষার পরেই।

## Kothok-এ কোথায়

- ছাঁকনিটা আগে থেকেই [retrieval.sql](../../../../kothok/backend/app/modules/answer_engine/retrieval.sql)-এ আছে।
- Column-গুলো আছে [chunk migration](../../../../kothok/backend/alembic/versions/0004_add_knowledge_chunk_table.py)-এ।
- F3 জোড়া দেয় অনুমোদনের পাতা আর আসল release নম্বর (তার আগে পর্যন্ত একটা stub `1` ফেরত দেয়)।

mini-kothok-এর [knowledge.py](../../../mini-kothok/app/knowledge.py)-তে `approve()` এক transaction-এ সব করে: release বাড়ায়, পুরোনো সারি শেষ করে, নতুন সারি শুরু করে, একটা version বানায়।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-21 -->

## অনুশীলন: lab `releases` আর mini ধাপ 6

- 🟢 `valid_in` · 🟡 `knowledge` · 🔴 `approve_change`

```bash
python3 practice/check.py releases
```

mini-kothok-এ সারিগুলো দেখুন:

```bash
docker compose exec db psql -U admin mini -c "SELECT name, value, review_status, release_from, release_to FROM fact ORDER BY name, release_from"
```

🔴 দুজন মানুষ একই মুহূর্তে আলাদা source অনুমোদন দিল। `approve()`-এর কোন লাইন তাদের একজনের পর একজন করায়? সেটা না থাকলে কী ভুল হতে পারত?

<details><summary>উত্তর</summary>

সবার আগে আসে `UPDATE workspace SET release = release + 1`। এটা সারিটাকে lock করে, তাই দ্বিতীয় অনুমোদন অপেক্ষা করে। না থাকলে দুজনেই একই release নম্বর পেতে পারত, বা একজন আরেকজনের বিরোধী fact দেখতেই পেত না।
</details>

## নিজেকে যাচাই করুন

<details><summary>Cache key-তে release নম্বর থাকতেই হবে কেন?</summary>

নইলে version 2 এমন উত্তর দিতে পারে যা version 1 জমা করেছিল: পুরোনো দাম।
</details>

## সারাংশ

মানুষ অনুমোদন দেয়, release সেই অবস্থার নম্বর দেয়, আর সারি বলে কখন থেকে কখন পর্যন্ত সে চালু। তাই পরীক্ষা দেওয়া version সবসময় ঠিক সেই জ্ঞান থেকেই উত্তর দেয়, যেটা দিয়ে তার পরীক্ষা হয়েছিল।
