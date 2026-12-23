# গাইড 18: Docker, শূন্য থেকে গভীর

**কার জন্য:** একদম নতুনদের · **ধরন:** এই ল্যাপটপে মাপা, 2026-12-23 · **অনুশীলন:** `first-app/`-এর ছোট অ্যাপ, mini-kothok

## কী

**Docker** একটা প্রোগ্রামকে তার নিজের বন্ধ ঘরে চালায়, প্রোগ্রামের যা যা লাগে সব সহ। ঘরটার নাম **container**। যে বাঁধা বাক্স থেকে ঘর বানানো হয়, তার নাম **image**।

## কেন

আপনার প্রোগ্রামের লাগে Python 3.12, কিছু library আর কিছু setting। সহকর্মীর আছে Python 3.10। সার্ভারে কোনোটাই নেই। Docker ছাড়া হাতে হাতে তিনবার ঠিক করতে হয়। Docker থাকলে একবার বাঁধেন, আর সব জায়গায় একইভাবে চলে।

## ছবি

```
 Dockerfile ──build──► IMAGE ──run──► CONTAINER ──► your program
 (recipe, text)        (packed box,   (a room made      │
                        never changes) from the box)    ├── port:    a door to the outside
                                                        ├── network: a street to other containers
                                                        └── volume:  a cupboard that stays
```

| জিনিস | কীসের মতো | Container মুছলে |
|---|---|---|
| Image | কেকের ছাঁচ | থাকে |
| Container | একটা কেক | চলে যায় |
| Volume | ঘরের বাইরের আলমারি | **থাকে** |

## ধাপ 1: শূন্য

**1. যা কখনো install করেননি, সেটা চালান।**

```bash
docker run --rm alpine echo "hello from a container"
```

Docker `alpine` নামের image খোঁজে (খুব ছোট একটা Linux)। না থাকলে নামিয়ে আনে। তারপর একটা container বানায়, `echo` চালায়, আর `--rm` শেষে container মুছে দেয়। এই ল্যাপটপে লেগেছে প্রায় **0.5 s**।

**2. মূল প্রোগ্রাম যতক্ষণ, container ততক্ষণ।** `echo` শেষ হয়, তাই container-ও শেষ। Web server শেষ হয় না, তাই তার container থেকে যায়।

**3. প্রতিদিনের পাঁচটা কমান্ড।**

| কমান্ড | কোন প্রশ্নের উত্তর দেয় |
|---|---|
| `docker ps` | কী চলছে? (`-a` দিলে থামাগুলোও দেখায়) |
| `docker logs NAME` | সে কী বলেছে? |
| `docker exec -it NAME sh` | ভেতরে গিয়ে দেখতে পারি? |
| `docker stop NAME` | দয়া করে শেষ করো |
| `docker rm NAME` | থামা container মুছে ফেলো |

**4. Container ছোট কম্পিউটার নয়।** এটা আপনার Linux-এর সাধারণ একটা process। একই API আমরা দুই দিক থেকে দেখেছি:

```
 inside the container:   process number 1
 on the laptop:          process number 99521     the same program
 Linux version:          6.12.122 on both sides   one shared kernel
```

*Kernel* হলো Linux-এর হৃৎপিণ্ড। Virtual machine নিজেরটা সাথে আনে, তাই বড় আর চালু হতে ধীর। Container আপনারটা ধার নেয়, আর আধা সেকেন্ডে চালু হয়।

## ধাপ 2: মাঝারি

**5. নিজের image বানান।** এটাই আমাদের ছোট অ্যাপের পুরো [Dockerfile](../../first-app/step-1/Dockerfile):

```dockerfile
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim
WORKDIR /srv
COPY requirements.txt .
RUN uv pip install --system -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

`RUN` চলে **একবার, build-এর সময়**। `CMD` চলে **প্রতিবার container চালু হলে**। এই দুটো গুলিয়ে ফেলা খুব চেনা ভুল।

**6. প্রতিটা লাইন একটা layer।** `docker history first-app-api` তাদের আকার দেখায়:

| লাইন | আকার | কত ঘন ঘন বদলায়? |
|---|---|---|
| `RUN uv pip install` | 44.1 MB | কদাচিৎ |
| `COPY . .` | 28.7 kB | প্রতিবার save করলে |

তাই বড় লাইনটা **আগে**। কোড বদলালে Docker ওই 44 MB আবার ব্যবহার করে, শুধু ছোট layer-টা নতুন করে বানায়।

**7. Port: একটা দরজা খুলুন।** `-p 127.0.0.1:8400:8000` মানে: ল্যাপটপের 8400 দরজা container-এর 8000 দরজায় নিয়ে যায়। দুটো ঠিকানা সবাইকে একবার ভোগায়:

| ঠিকানা | কোথায় | মানে |
|---|---|---|
| `--host 0.0.0.0` | container-এর **ভেতরে** | সব দরজায় কান পাতো। এখানে `127.0.0.1` দিলে বাইরের কেউ প্রোগ্রামে পৌঁছায় না |
| `-p 127.0.0.1:...` | **ল্যাপটপে** | শুধু এই ল্যাপটপ ঢুকতে পারে, পুরো Wi-Fi নয় |

**8. Network: container একে অন্যকে নাম দিয়ে খোঁজে।** Compose একটা নিজস্ব network বানায়। আমরা api container-কে জিজ্ঞেস করেছি `db` কে:

```
 172.19.0.2      db
 172.19.0.3      redis
```

তাই ঠিকানা হলো `db:5432`। Container-এর ভেতরে `localhost` মানে সেই container নিজেই।

**9. Volume: যা থাকতেই হবে।** চলমান container-এ আমরা একটা ফাইল লিখেছি, তারপর container নতুন করে বানিয়েছি। ফাইলটা **নেই**। Database-এর volume আছে, তাই তার row থেকে গেছে। নিয়ম: container যেকোনো সময় মরতে পারে, তাই জরুরি কিছু শুধু তার ভেতরে থাকবে না।

**10. Setting আসে বাইরে থেকে।** একই image ল্যাপটপেও চলে, সার্ভারেও চলে। শুধু environment variable আলাদা, যেমন `DATABASE_URL`। Dockerfile-এ কখনো password লিখবেন না: image যার কাছে আছে, সে-ই পড়তে পারে।

## ধাপ 3: গভীর

**11. ঘরটা কীভাবে তৈরি হয়।** হাতিয়ারগুলো Linux-এর, Docker শুধু ব্যবহার করে:

| Linux-এর হাতিয়ার | Container কী পায় |
|---|---|
| Namespaces | নিজের দৃষ্টি: process, network, ফাইল, নাম |
| Cgroups | সীমা: কতটা memory আর CPU |
| OverlayFS | শুধু-পড়া image layer, ওপরে পাতলা একটা লেখার layer |

**12. সীমা সত্যিই সীমা।** একটা container-কে 64 MB দিয়ে Python-কে 300 MB চাইতে বলেছি। Linux সাথে সাথে তাকে মেরে ফেলেছে: **exit code 137**। 137 দেখলে আগে memory-র কথা ভাবুন।

**13. ভদ্রভাবে থামানো।** `docker stop` আগে `SIGTERM` সংকেত পাঠায় ("দয়া করে শেষ করো"), 10 সেকেন্ড অপেক্ষা করে, তারপর `SIGKILL` দেয়।

| মূল প্রোগ্রাম | থামতে সময় | Exit code |
|---|---|---|
| Uvicorn | 0.6 s | 0: ঠিকমতো বিদায় নিয়েছে |
| যে shell script সংকেত শোনে না | 10.3 s | 137: মেরে ফেলা হয়েছে |

মেরে ফেলা প্রোগ্রাম হাতের request শেষ করতে পারে না। তাই `CMD` তালিকার মতো লেখা হয়, `["uvicorn", ...]`: তখন সংকেত সরাসরি uvicorn পায়, মাঝখানে কোনো shell থাকে না।

**14. Container-এর ভেতরে root।** আমাদের ছোট অ্যাপ ভেতরে `root` হয়ে চলে। সে বন্ধ ঘরে আছে ঠিকই, কিন্তু একটা দেয়াল কম মানে একটা দেয়াল কম। সার্ভারের image-এ `USER app` লাইন থাকা উচিত। Kothok-এর backend image-এও এখনো নেই: review-এ তোলার মতো ভালো প্রশ্ন ([পাঠ 41](../lessons/part-9-ship/41-security.md))।

**15. Docker disk খেয়ে ফেলে।** পুরোনো image, build cache আর volume না মোছা পর্যন্ত থাকে।

```bash
docker system df
```

আগে দেখুন, পরে মুছুন। `docker image prune` শুধু নামহীন image মোছে। `docker volume prune` **তথ্য** মুছে ফেলতে পারে। এটাতে সাবধান।

## যখন কাজ করে না

| যা দেখেন | সম্ভাব্য কারণ | কোথায় দেখবেন |
|---|---|---|
| `port is already allocated` | অন্য প্রোগ্রাম এই দরজা ব্যবহার করছে | `docker ps`, বা বাঁ দিকের নম্বর বদলান |
| `Exited (1)` বা `Exited (3)` | প্রোগ্রাম error দিয়ে থেমেছে | `docker logs NAME`, **শেষের** লাইনগুলো পড়ুন |
| `Exited (137)` | বেশি memory, বা মেরে ফেলা হয়েছে | `docker stats --no-stream` |
| চলছে, কিন্তু ব্রাউজার পৌঁছায় না | প্রোগ্রাম ভেতরে `127.0.0.1`-এ কান পেতেছে | `--host 0.0.0.0` |
| `could not translate host name "db"` | অন্য network, বা service চলছে না | `docker compose ps` |
| কোড বদলেছেন, কিছুই বদলায় না | পুরোনো image চলছে | `docker compose up -d --build` |

## Kothok-এ কোথায়

- Image: [backend/Dockerfile](../../../kothok/backend/Dockerfile)। ক্রম আমাদেরটার মতোই: আগে library-র তালিকা, পরে কোড।
- সব প্রোগ্রাম একসাথে: [docker-compose.yml](../../../kothok/docker-compose.yml), ব্যাখ্যা [পাঠ 09](../lessons/part-2-docker/09-kothok-docker-tour.md)-এ।
- সার্ভারে: [পাঠ 43](../lessons/part-9-ship/43-deployment.md)।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g18 -->

## অনুশীলন

কাজ করুন `kothok-learning/first-app/step-1` ফোল্ডারে।

- 🟢 অ্যাপ চালু করুন, দেখুন, সে কী বলেছে পড়ুন:

```bash
docker compose up -d --build --wait
```

```bash
docker compose logs api
```

- 🟡 `main.py`-তে `I do not know that` লেখাটা বদলে প্রথম কমান্ড আবার চালান। কোন ধাপগুলো `CACHED` বলে? এবার `requirements.txt` বদলান (একটা খালি লাইন যোগ করুন)। এখন কী আলাদা, আর কেন?
- 🔴 Dockerfile-এ `0.0.0.0` বদলে `127.0.0.1` করে আবার চালু করুন। Container চলে, কিন্তু `curl localhost:8400/docs` কাজ করে না। দরজার ছবি দিয়ে বোঝান। `git restore Dockerfile` দিয়ে ঠিক করুন।

থামান আর পরিষ্কার করুন:

```bash
docker compose down
```

## নিজেকে যাচাই করুন

<details><summary>Image আর container-এর তফাত কী?</summary>

Image হলো বাঁধা বাক্স, কখনো বদলায় না। Container হলো তা থেকে বানানো চলমান ঘর। এক image থেকে দশটা container বানানো যায়।
</details>
<details><summary>COPY requirements.txt কেন COPY . . -এর আগে?</summary>

Library কম বদলায়, কিন্তু বড়। কোড আগে থাকলে ছোট প্রতিটা বদলে সব library আবার install হতো।
</details>
<details><summary>Container দেখাচ্ছে exit code 137। সাধারণত কোন দুটো কারণ?</summary>

সে সীমার চেয়ে বেশি memory নিয়েছে, বা `docker stop`-এর পর 10 সেকেন্ডে শেষ হয়নি বলে মেরে ফেলা হয়েছে।
</details>

## সারাংশ

Image হলো বাঁধা বাক্স, container তা থেকে বানানো চলমান ঘর। Port হলো দরজা, network হলো রাস্তা, volume হলো আলমারি যা থেকে যায়। নিচে শুধু Linux: সাধারণ একটা process, নিজের দৃষ্টি আর সীমা সহ।
