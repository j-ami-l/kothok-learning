# পাঠ 07: Docker-এর গোড়ার কথা

**ফিচার:** F0-2 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 18: Docker, শূন্য থেকে গভীর](../../guides/g18-docker.md)

## কী

**Docker** একটা প্রোগ্রামকে তার যা যা লাগে সব সহ একটা **image**-এ ভরে দেয়। চলমান image-কে বলে **container**।

```
 Dockerfile ──build──► Image ──run──► Container
  (recipe)             (frozen meal)   (hot meal on the table)
```

## কেন

Kothok-এর লাগে pgvector সহ PostgreSQL, Redis, ফাইল রাখার জায়গা, Python আর Node, সব নির্দিষ্ট version-এ। Docker ছাড়া প্রত্যেকে হাতে হাতে install করে আলাদা আলাদা ফল পায়: "আমার কম্পিউটারে তো চলে"।

Container **কোনো** আস্ত নকল কম্পিউটার নয়। এটা আপনার Linux-এর একটা সাধারণ process, শুধু সে নিজের আলাদা ফাইল, network আর process তালিকা দেখে। তাই প্রায় এক সেকেন্ডেই চালু হয়।

## ছবি

<!-- viz:07 -->

## ধাপে ধাপে: একটা Dockerfile

এটা mini-kothok-এর [Dockerfile](../../../mini-kothok/Dockerfile):

| লাইন | মানে |
|---|---|
| `FROM ghcr.io/astral-sh/uv:python3.12-...` | Python আর uv আছে এমন তৈরি image থেকে শুরু |
| `WORKDIR /srv` | এই ফোল্ডারে কাজ করো |
| `COPY pyproject.toml uv.lock ./` | শুধু library-র তালিকাটা আনো |
| `RUN uv sync --frozen` | Lock ফাইলে লেখা ঠিক সেই version-গুলো install করো |
| `COPY . .` | এবার আমাদের কোড আনো |
| `CMD ["uvicorn", ...]` | যে প্রোগ্রামটা চালু হবে |

## এখানেই চেষ্টা করুন

<!-- viz:07-layers -->

## মনে রাখার মতো একটাই কৌশল: layer

প্রতিটা লাইন একটা **layer** বানায়, আর Docker পুরোনো layer রেখে দেয়। কোনো লাইনের জিনিস না বদলালে সেই layer আবার ব্যবহার হয়। প্রথম যে লাইনটা বদলাবে, **তার নিচের সব কাজ আবার করতে হয়**।

```
 Good order                     Bad order
 1 FROM            cached       1 FROM           cached
 2 COPY lock file  cached       2 COPY . .       changed!
 3 install         cached       3 install        again, every time
 4 COPY code       changed
```

এখানে মেপে দেখেছি: প্রথমবার build আর চালু হতে লেগেছে **5.7 s** (মূল image আর package আগেই নামানো ছিল)। এক লাইন কোড বদলানোর পর build লেগেছে **0.8 s**।

## আরও চারটা শব্দ

| শব্দ | মানে |
|---|---|
| Volume | এমন ফোল্ডার, যা container মুছলেও থেকে যায় |
| Port mapping `8100:8000` | আপনার ল্যাপটপের 8100 দরজা যায় container-এর 8000 দরজায় |
| Registry | Image-এর দোকান (Docker Hub, ghcr.io) |
| Tag | Version, যেমন `redis:8.12.2-alpine` |

Kothok নির্দিষ্ট tag ব্যবহার করে, কখনো `latest` নয়: কালকের `latest` অন্য কিছু হতে পারে।

## করে ফেলুন: mini ধাপ 1

`kothok-learning/mini-kothok` ফোল্ডারে:

```bash
docker compose up -d --build --wait api
```

```bash
docker compose ps
```

```bash
docker compose exec api sh -c "whoami; ls; python --version"
```

শেষ কমান্ডটা container-এর *ভেতরে* যায়। তার ফাইল আর আপনার ফাইল এক নয়।

## Kothok-এ কোথায়

[backend/Dockerfile](../../../../kothok/backend/Dockerfile) একই ক্রম মেনে চলে। একটাই backend image দিয়ে `api` আর `worker` চলে; শুধু চালু করার কমান্ড আলাদা।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-07 -->

## অনুশীলন

- 🟢 তিনটা কমান্ড চালান। ভেতরে আপনি কোন user? কোন ফোল্ডারে?
- 🟡 `app/static/index.html`-এ একটা লেখা বদলে আবার build করুন: `docker compose build api`। Output-এ `CACHED` শব্দটা খুঁজুন। কোন ধাপগুলো আবার চলল?
- 🔴 Dockerfile-এ `COPY . .` লাইনটা install-এর ওপরে তুলুন। এক লাইন কোড বদলে build করুন, আর সময় মেলান। তারপর `git restore Dockerfile` দিয়ে আগের মতো করুন।

## নিজেকে যাচাই করুন

<details><summary>Database-এর container মুছে দিলেন। তথ্য কি চলে গেল?</summary>

Volume-এ থাকলে যায়নি। `docker compose down` volume রেখে দেয়। `down -v` সেগুলো মুছে ফেলে।
</details>
<details><summary>`.dockerignore` ফাইল কেন লাগে?</summary>

`.env` (গোপন তথ্য) আর `.venv` (অনেক বড়) এর মতো ফাইল image-এ ঢুকতে দেয় না।
</details>

## সারাংশ

Dockerfile হলো রেসিপি, image হলো ফল, container হলো তার চলমান কপি। যা কম বদলায় সেটা ওপরে রাখুন, build দ্রুত থাকবে।

**শূন্য থেকে গভীরে:** [গাইড 18: Docker, শূন্য থেকে গভীর](../../guides/g18-docker.md)
