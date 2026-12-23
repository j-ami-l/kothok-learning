# পাঠ 09: Kothok-এর Docker, লাইন ধরে ধরে

**ফিচার:** F0-2 · 🧱 কোড আজই Kothok-এ আছে

## কী

Kothok-এর **আসল** Docker ফাইলগুলোর ভেতর দিয়ে হাঁটা। সব ভাবনা আপনি 07 আর 08 নম্বর পাঠ থেকেই জানেন। এবার পুরো আকারে দেখুন।

## কেন

"চালু হচ্ছে না" হলে আপনি এই ফাইলটাই খুলবেন। এটা চেনা থাকলে ঘণ্টার পর ঘণ্টা বাঁচে।

## ছবি

<!-- viz:09 -->

```
                        your laptop (127.0.0.1)
      3000            8000          5432      6379        8333
       │               │             │         │           │
 ┌─────▼────┐   ┌──────▼───┐   ┌─────▼──┐ ┌────▼───┐ ┌─────▼─────┐
 │ frontend │──►│   api    │──►│   db   │ │ redis  │ │ seaweedfs │
 │ Next.js  │   │ FastAPI  │   │ pg17 + │ │ queue, │ │ files, S3 │
 └──────────┘   └──────────┘   │ vector │ │ cache  │ └─────▲─────┘
                ┌──────────┐   └────▲───┘ └────▲───┘       │
                │  worker  │────────┴──────────┴───────────┘
                └──────────┘
   profile "tools": storage-check, backend (only when you call them)
```

## ধাপে ধাপে

[docker-compose.yml](../../../../kothok/docker-compose.yml) আর [docker-compose.override.yml](../../../../kothok/docker-compose.override.yml) খুলুন।

| Service | কেন আছে | এটা খেয়াল করুন |
|---|---|---|
| `db` | ব্যবসার সব তথ্য, সাথে vector | TCP দিয়ে healthcheck, init ফোল্ডার শুধু পড়া যায় |
| `redis` | Job queue, cache | নির্দিষ্ট version |
| `seaweedfs` | ফাইল, S3-র ভাষায় কথা বলে | Cloud storage-এর বদলে নিজের কম্পিউটারে |
| `api` | Dashboard-এর API আর চ্যাট | সুস্থ service-এর জন্য অপেক্ষা করে |
| `worker` | ধীর কাজ | api-র একই image, অন্য কমান্ড |
| `frontend` | Dashboard | Override ফাইলে hot reload |

**Database-এর প্রথম চালু হওয়া।** [01-roles.sh](../../../../kothok/docker/db/init/01-roles.sh) একবারই চলে, শুধু volume খালি থাকলে। এটা:

1. `vector` আর `pg_trgm` extension চালু করে,
2. `app` role বানায়, যে row security এড়াতে **পারে না** (`NOBYPASSRLS`)।

পরে এই ফাইল বদলালে আপনার ল্যাপটপে কিছুই হবে না, কারণ আপনার volume আর খালি নেই। সবাই জীবনে একবার এতে অবাক হয়।

**Port বাঁধা থাকে 127.0.0.1-এ।** তা না হলে আপনার Wi-Fi-তে থাকা যে কেউ আপনার database খুলতে পারত।

## Makefile: ছোট ছোট নাম

| কমান্ড | কী করে |
|---|---|
| `make up` | সব চালু করে, সুস্থ হওয়া পর্যন্ত অপেক্ষা করে |
| `make ps`, `make logs` | দেখায় |
| `make migrate` | টেবিলগুলো হালনাগাদ করে |
| `make seed` | Demo তথ্য যোগ করে |
| `make test`, `make lint` | কোড যাচাই করে |
| `make down` | থামায়, তথ্য রেখে দেয় |
| `make down-volumes` | থামায় আর **নিজের কম্পিউটারের সব তথ্য মুছে দেয়** |

## গল্প: "আমার ফাইল সারাজীবন pending"

Upload হচ্ছিল, কিন্তু status `pending`-এই থেকে যাচ্ছিল। কোথাও কোনো error নেই। কারণ: Compose-এ `worker` service-টাই ছিল না। API বোর্ডে কাজ লিখে রাখছিল, কিন্তু রান্নাঘর ছিল না (সমাধান PR 87-তে)।

mini-kothok বানানোর সময়ও এটা হয়েছে: প্রথম source-টা বানানো হয়েছিল worker আসার আগে, আর সেটা `pending` থেকে গেছে।

**কীভাবে ভাববেন:** job-টার পিছু নিন। সেটা কি তৈরি হয়েছিল? Queue-তে আছে? কেউ কি সেটা নিচ্ছে?

## আসল সার্ভারে

একই মূল ফাইল সার্ভারেও চলে। Production ফাইলটা যোগ করে Caddy, memory-র সীমা, আর database-এর port বন্ধ রাখে ([পাঠ 43](../part-9-ship/43-deployment.md))। Voice-এর জন্য যোগ হয় LiveKit আর `voice-agent`।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-09 -->

## অনুশীলন

- 🟢 আসল `kothok` ফোল্ডারে শুধু `docker compose ps` চালান। প্রতিটা লাইন ছবির সাথে মেলান।
- 🟡 mini-kothok-কে গল্পের মতো ভাঙুন: `docker compose stop worker`, একটা source যোগ করুন, দেখুন সেটা `pending` থাকে। তারপর `docker compose start worker`। অপেক্ষায় থাকা source-টার কী হয়, কেন?
- 🔴 Worker থামা অবস্থায় queue-তে সারিটা খুঁজুন: `docker compose exec redis redis-cli zrange arq:queue 0 -1`। তারপর দেখুন `arq:job:<id>`-এর ভেতরে কী আছে (`type` আর `ttl`)।

<details><summary>🟡-এর উত্তর</summary>

সেটা `done` হয়ে যায়। Job-টা Redis-এ অপেক্ষা করছিল। Queue "চাওয়া হয়েছে" আর "করা হয়েছে"-কে আলাদা রাখে, তাই worker কিছুক্ষণ থেমে থাকলেও কিছু হারায় না।
</details>

## নিজেকে যাচাই করুন

<details><summary>api আর worker একই image ব্যবহার করে কেন?</summary>

যাতে দুজনের কোড সবসময় এক থাকে। তখন worker-এর test ঠিক সেই engine-কেই পরীক্ষা করে, যেটা api-তে কাস্টমাররা ব্যবহার করে।
</details>

## সারাংশ

Kothok-এর Docker মানে ছয়টা service, নির্দিষ্ট version, health check আর নিজের কম্পিউটারে সীমাবদ্ধ port। কিছু আটকে গেলে তথ্যের পিছু নিয়ে এক বাক্স থেকে আরেক বাক্সে যান, যতক্ষণ না পান কোনটা নেই বা অসুস্থ।

**শূন্য থেকে গভীরে:** [গাইড 18: Docker, শূন্য থেকে গভীর](../../guides/g18-docker.md) · [গাইড 19: চার ধাপে নিজের প্রথম backend](../../guides/g19-first-app.md)
