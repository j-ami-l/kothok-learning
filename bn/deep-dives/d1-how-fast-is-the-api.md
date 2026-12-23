# গভীরে 1: API কত দ্রুত?

**ধরন:** আসল Kothok কোডে মাপা, 2026-12-23

## কী

**API request** হলো ব্রাউজার থেকে সার্ভারে একটা প্রশ্ন, আর তার উত্তর। এখানে আমরা একটা request-এর পিছু নেব আর millisecond গুনব। এক সেকেন্ডে 1000 millisecond (ms)।

## কেন

"App-টা ধীর" কোনো কাজের কথা নয়। "4.5 ms-এর মধ্যে database নেয় 3" কাজের কথা। যেটা আঙুল দিয়ে দেখাতে পারেন, শুধু সেটাই ঠিক করতে পারেন।

## ছবি

<!-- viz:d1-path -->

## ধাপে ধাপে

**1. Connection।** ব্রাউজার আর সার্ভার আগে পরিচিত হয় (TCP), আর internet-এ encryption নিয়েও একমত হয় (TLS)। এতে পুরো কয়েকবার যাওয়া-আসা লাগে। তাই ব্রাউজার লাইনটা খোলা রেখে আবার ব্যবহার করে: **keep-alive**।

**2. দরজাগুলো।** আগে চলে CORS, CSRF আর request ID। এগুলো memory-র ভেতরে ছোট ছোট যাচাই।

**3. Router আর session।** FastAPI ঠিক function-টা খুঁজে নেয়। Cookie বলে দেয় আপনি কে।

**4. Database।** সাধারণত এটাই সবচেয়ে বড় অংশ। Kothok-এ একটা তালিকার request কয়েকটা ছোট কাজ করে:

| Database-এ যাওয়া | কেন |
|---|---|
| "তুমি কি এখনও আছ?" (`pool_pre_ping`) | মরা connection যেন কাস্টমারের request নষ্ট না করে |
| Workspace-এর জন্য `set_config(...)` | RLS শুধু আপনার সারি দেখায় ([পাঠ 13](../lessons/part-3-backend/13-tenant-isolation.md)) |
| আসল `SELECT` | যে তথ্য চেয়েছেন |

**5. উত্তর।** Pydantic গঠন মিলিয়ে JSON লেখে।

## আসল সংখ্যা

Demo তথ্য সহ Kothok-এর আলাদা একটা কপি চালু করে প্রতিটা ঠিকানায় 300 বার প্রশ্ন করেছি, একটার পর একটা:

<!-- viz:d1-numbers -->

| ঠিকানা | p50 | p95 | কী লাগে |
|---|---|---|---|
| `/health` | 1.4 ms | 1.9 ms | কিছুই না: এটা framework-এর নিজের দাম |
| `/api/v1/auth/me` | 1.7 ms | 2.2 ms | সই করা development cookie, কোনো তালিকা নেই |
| `/api/v1/agents/versions` | 3.6 ms | 5.9 ms | Database |
| `/api/v1/sources` | 4.5 ms | 6.2 ms | Database |

কীভাবে পড়বেন:

- `/sources` থেকে `/health` বাদ দিলে প্রায় **3 ms**। মোটামুটি এটাই database-এর কাজের দাম।
- প্রথম দিকের `/sources` request অনেক ধীর ছিল: প্রথম 20টায় p95 ছিল **40 ms**। তখনও connection খোলা হচ্ছিল। একে বলে **cold start**।
- প্রতিটা request-এ **নতুন** connection নিলে `/health`-এ লেগেছে 1.4-এর জায়গায় 3.2 ms। মানে এক ল্যাপটপের ভেতরেও keep-alive অর্ধেকের বেশি বাঁচায়।

**সৎ সীমাবদ্ধতা:** client আর সার্ভার একই ল্যাপটপে ছিল, আর demo দোকানটা প্রায় খালি। Internet-এ network যোগ হয়: ঢাকা থেকে সিঙ্গাপুর গিয়ে ফিরতে প্রায়ই 50 থেকে 80 ms, আমাদের সব কোডের চেয়ে অনেক বেশি।

## এটা কী শেখায়

```
 our code            ▏ 1.4 ms
 + database          ▎ 4.5 ms
 + network to Asia   ███████ 50-80 ms
 + language model    ████████████████████████████████████ 400 ms
```

তাই Kothok Python-এর এক millisecond নিয়ে লড়ে না। লড়ে **কম যাওয়া-আসা** আর **কম মডেল call**-এর জন্য। সেটাই [পাঠ 27](../lessons/part-6-latency/27-parallel.md) আর [পাঠ 28](../lessons/part-6-latency/28-cache-facts-rerank.md)।

## Kothok-এ কোথায়

- দরজা আর router: [main.py](../../../kothok/backend/app/main.py)
- Database connection আর workspace-এর নিয়ম: [db.py](../../../kothok/backend/app/core/db.py)
- লক্ষ্য: dashboard-এর request p95-এ 500 ms-এর নিচে ([SRS](../../../kothok/docs/01-requirements/srs.md)-এ NFR-P-05)

## অনুশীলন

- 🟢 Kothok চালু করুন (`make up`), http://localhost:3000/bn/sources খুলুন, F12 চেপে **Network** বাছুন। একটা request-এ click করুন, তারপর **Timing**। "Waiting for server response" খুঁজুন।
- 🟡 `/health` দশবার মাপুন। প্রথমটা কি ধীর?

```bash
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null -w '%{time_total}\n' http://localhost:8000/health; done
```

- 🔴 একটা পাতার তিনটা তালিকা লাগে। প্রতিটায় সার্ভারে 5 ms আর network-এ 60 ms। একটার পর একটা করলে কত? একসাথে করলে কত? (195 ms আর প্রায় 65 ms।)

## নিজেকে যাচাই করুন

<details><summary>চালু হওয়ার পর প্রথম request এত ধীর কেন?</summary>

Database-এর connection খুলতে হয়, আর কোড ও তথ্য তখনও memory-তে নেই। পরের request-গুলো তৈরি জিনিসই ব্যবহার করে।
</details>

<details><summary>API-টা আরও দ্রুত কোনো ভাষায় লিখলে চ্যাটের কাস্টমারের কি লাভ হতো?</summary>

প্রায় না। 500 বা তার বেশি ms-এর মধ্যে আমাদের মাত্র কয়েক ms। বড় অংশ হলো মডেল আর network।
</details>

## সারাংশ

একটা request-এ framework নেয় প্রায় 1.4 ms, আর database সহ আরও প্রায় 3 ms। Connection খোলা রাখুন, কম যাওয়া-আসা করুন, আর আগে সবচেয়ে বড় অংশটা দেখুন।
