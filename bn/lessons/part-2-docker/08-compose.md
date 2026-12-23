# পাঠ 08: Docker Compose

**ফিচার:** F0-2 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 18: Docker, শূন্য থেকে গভীর](../../guides/g18-docker.md)

## কী

**Docker Compose** একটা ফাইল, `compose.yml`, থেকে অনেকগুলো container একসাথে চালু করে।

## কেন

Kothok-এর লাগে database, Redis, storage, API, worker আর frontend। রোজ সকালে হাতে হাতে ছয়টা প্রোগ্রাম, ঠিক ক্রমে, ঠিক setting দিয়ে চালু করবেন? না। একটাই কমান্ড।

## ছবি: mini-kothok চালু হওয়ার ক্রম

<!-- viz:08 -->

```
 db ──healthy──► migrate ──finished OK──┬──► api ──healthy──► ready
                                        └──► worker
 redis ──healthy────────────────────────┘
```

## ধাপে ধাপে: ফাইলটার অংশগুলো

এই পাঠের পাশে [compose.yml](../../../mini-kothok/compose.yml) খুলে রাখুন।

**1. Service।** প্রতিটা একটা container। Compose-এর নিজস্ব network-এর ভেতরে তার নামটাই তার **ঠিকানা**।

```
 From inside a container:   db:5432            (service name, inner port)
 From your laptop:          localhost:55432    (mapped port)
```

api container-এর ভেতরে `localhost` মানে *api container নিজেই*। সেখানে database-এর জন্য `localhost` লেখা নতুনদের সবচেয়ে সাধারণ ভুল।

**2. Environment।** Setting আসে কোডের বাইরে থেকে। `${APP_PASSWORD:?copy .env.example to .env}` মানে: এটা না থাকলে এই লেখা দেখিয়ে থেমে যাও। খালি password নিয়ে চালু হওয়ার চেয়ে এটা ভালো।

**3. Healthcheck।** "চালু হয়েছে" মানে "তৈরি" নয়। Database-এর process মুহূর্তেই চালু হয়, কিন্তু connection নিতে কয়েক সেকেন্ড লাগে। Healthcheck বারবার জিজ্ঞেস করে: *তুমি কি তৈরি?*

**4. শর্ত সহ depends_on।**

| শর্ত | কতক্ষণ অপেক্ষা |
|---|---|
| `service_healthy` | Healthcheck পাস করা পর্যন্ত |
| `service_completed_successfully` | একবারের কাজটা ভুল ছাড়া শেষ হওয়া পর্যন্ত |

**5. Volume** তথ্য ধরে রাখে। **mem_limit** একটা container-কে সব memory খেয়ে ফেলতে দেয় না।

**6. দুটো ফাইল।** Compose নিজেই `compose.yml`-এর সাথে `compose.override.yml` জোড়া দেয়। মূল ফাইল সব জায়গায় এক। Override ফাইল শুধু ল্যাপটপের জন্য: খোলা port আর hot reload (ফাইল save করলেই প্রোগ্রাম নতুন করে চালু হয়)।

## সহজে চোখ এড়ায় এমন একটা ফাঁদ

PostgreSQL-এর image আপনার শুরুর script চালানোর সময় একটা **সাময়িক** সার্ভার চালু করে, তারপর আবার নতুন করে শুরু হয়। ভেতরের socket দিয়ে healthcheck করলে সে খুব আগেই "তৈরি" বলে ফেলে। আমাদের check-এ `-h 127.0.0.1` আছে, কারণ সাময়িক সার্ভার ওখানে শোনে না। একই কারণে Kothok-এও একই লাইন আছে।

## করে ফেলুন: mini ধাপ 2

```bash
docker compose up -d --build --wait api worker demo-site
```

```bash
docker compose logs migrate
```

```bash
docker compose exec api python -c "import socket; print(socket.gethostbyname('db'))"
```

শেষেরটা দেখায় যে `db` নামটা ভেতরের একটা ঠিকানা হয়ে যায়।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-08 -->

## অনুশীলন

- 🟢 `docker compose stop redis` দিয়ে Redis থামান। `/health` চান, তারপর চ্যাট করে দেখুন। কী এখনও চলে? ঠিক করুন: `docker compose start redis`, তারপর `docker compose restart worker`। (ল্যাপটপে worker নিজে থেকে ফেরে না। [পাঠ 44](../part-9-ship/44-operations.md) কারণটা বোঝায়।)
- 🟡 `.env`-এর নাম বদলে `.env.off` করুন আর `docker compose config` চালান। লেখাটা পড়ুন। তারপর নাম ফিরিয়ে দিন।
- 🔴 `compose.yml`-এ `api`-র `depends_on` অংশটা সরিয়ে খালি database থেকে শুরু করুন: `docker compose down -v`, তারপর `up`। কী হয়, আর ফাইলের কোন লাইনটা তবু ব্যাপারটা সামলে নেয়? (ইঙ্গিত: `restart`।) `git restore compose.yml` দিয়ে আগের মতো করুন।

`down -v` শুধু mini-kothok-এর তথ্য মোছে। আসল `kothok` ফোল্ডারে এটা **কখনো** অনুশীলন করবেন না।

## নিজেকে যাচাই করুন

<details><summary>Migrate কেন আলাদা container, api চালু হওয়ার অংশ নয়?</summary>

আসল সার্ভারে api-র কয়েকটা কপি থাকতে পারে। প্রত্যেকে একই সময়ে database বদলাতে চাইত। তাই একটা কাজ, একবার, সবার আগে।
</details>

## সারাংশ

Compose একটা ফাইলেই পুরো সিস্টেম বর্ণনা করে: service, setting, health, ক্রম আর storage। Service-এর নামই ঠিকানা। "তৈরি" কথাটা "চালু"-র চেয়ে বেশি কিছু।

**শূন্য থেকে গভীরে:** [গাইড 18: Docker, শূন্য থেকে গভীর](../../guides/g18-docker.md) · [গাইড 19: চার ধাপে নিজের প্রথম backend](../../guides/g19-first-app.md)
