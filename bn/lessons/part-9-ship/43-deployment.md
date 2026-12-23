# পাঠ 43: Deployment: VPS, HTTPS, Vercel

**ফিচার:** REL-1 · 📐 ডিজাইন থেকে শেখানো

## কী

**Deployment** মানে প্রোগ্রামকে আপনার ল্যাপটপ থেকে এমন সার্ভারে নেওয়া, যেখানে সবাই পৌঁছাতে পারে।

## v1.0-এর পরে কেন?

Deploy করার মতো কিছু না থাকতেই সার্ভারের টাকা দেওয়া অপচয়। Compose দুই জায়গায় একইভাবে চলে, তাই আগে ল্যাপটপ ([ADR-0022](../../../../kothok/docs/03-decisions/adr/0022-deployment-contabo-vps-vercel.md))। বিপদ: কিছু সমস্যা শুধু online-এই দেখা দেয় (HTTPS, cookie, microphone, UDP)। তাই বড় দিনের অন্তত এক সপ্তাহ আগে deploy করুন।

## ছবি

<!-- viz:43 -->

```
 merge to main ─► CI green ─► build images ─► registry (ghcr.io, tag = commit)
                                                  │
     VPS:  pull ─► migrate ─► up -d ─► healthy? ──┤
                                        │ no      │ yes
                                        ▼         ▼
                              start the old tag   done

 app.domain ─► Vercel       api.domain ─► VPS ─► Caddy ─► api
```

## ধাপে ধাপে

**1. কোথায়?** Backend সিঙ্গাপুরের একটা **VPS**-এ (ভাড়া নেওয়া Linux কম্পিউটার): 6 vCPU, 12 GB। Frontend **Vercel**-এ। Vercel পাতার জন্য দারুণ, কিন্তু সেখানে লম্বা সময় চলা worker নেই, voice-এর জন্য UDP-ও নেই।

**2. Domain আর DNS।** DNS হলো ফোনবুক: `api.domain → 203.0.113.5`। `app.` আর `api.`-এর মধ্যে cookie ভাগ হতে হয়, তাই দুটোর মূল domain একই হতে হবে।

**3. Caddy দিয়ে HTTPS।** **Reverse proxy** দরজায় দাঁড়ায়, encryption করে, আর request ভেতরে পাঠায়। Caddy নিজেই certificate নেয়।

**4. বাকি সব বন্ধ করুন।** খোলা: 80, 443, LiveKit-এর port, আর শুধু key দিয়ে SSH। Database আর Redis-এর কোনো `ports:` লাইনই **নেই**।

ফাঁদ: Docker নিজের firewall নিয়ম নিজে লেখে, তাই `ufw` বন্ধ বললেও প্রকাশ করা একটা port খোলা থাকতে পারে। নিজের সার্ভার **বাইরে থেকে** পরীক্ষা করুন।

**5. Production-এর setting।** `APP_ENV=production`: dev লগইন নেই, API docs পাতা নেই, `Secure` cookie, default secret দিয়ে চালু হয় না। সব গোপন তথ্য আসে environment থেকে।

**6. Memory-র সীমা।** 12 GB, তার প্রায় 8.3 GB ভাগ করা (database 2, worker 2, voice 1.5, api 1.25...)। সীমা না থাকলে একটা crawl-এর জন্যই Linux database-কে মেরে ফেলতে পারে।

**7. যে image পরীক্ষা হয়েছে সেটাই deploy করুন।** CI-তে একবার build, tag হলো commit id। সার্ভারে কখনো build নয়। **Rollback** = পুরোনো tag চালু করা।

**8. Migration আর rollback।** নতুন database-কে কিছুদিন *পুরোনো* কোডের সাথেও চলতে হবে। তাই: আগে নতুন column যোগ করুন, তারপর ব্যবহার করুন, আর পুরোনোটা সরান পরের কোনো release-এ।

## মহড়া: ল্যাপটপে production-এর ধরন

mini-kothok-এর একটা production ফাইল আছে ([compose.prod.yml](../../../mini-kothok/compose.prod.yml)) আর একটা [Caddyfile](../../../mini-kothok/deploy/Caddyfile)। এটা অন্য একটা project নাম ব্যবহার করে, তাই আপনার সাধারণ mini-kothok যেমন আছে তেমনই থাকে।

```bash
docker compose -p mini-prod -f compose.yml -f compose.prod.yml up -d --build --wait
```

```bash
docker compose -p mini-prod -f compose.yml -f compose.prod.yml ps
```

Port-গুলো দেখুন: শুধু Caddy-র একটা বাইরের দিকে খোলা (8443)। তারপর:

```bash
curl -ki https://localhost:8443/health
```

`-k` দিলে Caddy-র নিজের বানানো certificate মেনে নেয়। আসল domain-এ এটা কখনো লাগে না।

পরিষ্কার করুন (`-v` শুধু `mini-prod`-এর তথ্য মোছে):

```bash
docker compose -p mini-prod -f compose.yml -f compose.prod.yml down -v
```

## Kothok-এ কোথায়

[architecture §11](../../../../kothok/docs/02-architecture/architecture.md): service, সীমা, port, ধারা। Task REL-1। পরিকল্পিত ফাইল `deploy/docker-compose.prod.yml`, `deploy/Caddyfile`, `deploy/livekit.yaml`।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-43 -->

## অনুশীলন

- 🟢 মহড়াটা করুন। ল্যাপটপ থেকে database-এ পৌঁছানোর চেষ্টা করুন। পারবেন না। কেন?
- 🟡 `curl -ki` দিয়ে 8443-এ লগইন করুন আর cookie-র লাইনে `Secure` খুঁজুন। Port 8100-এর সাথে মেলান।
- 🔴 দুটো `-f` ফাইলের নাম দিলে override ফাইল **আসে না**। এর জন্য কী কী আলাদা হয়, সব লিখুন।

## নিজেকে যাচাই করুন

<details><summary>সার্ভারে "git pull করে build" কেন খারাপ deployment?</summary>

চালু machine-এ অনেক memory লাগে, ফল CI-তে পরীক্ষা করা জিনিসের থেকে আলাদা হতে পারে, আর পেছনে ফিরতে আবার build করতে হয়, ততক্ষণ কাস্টমার অপেক্ষা করে।
</details>

## সারাংশ

একই Compose, আরও বন্ধ। HTTPS সহ একটা দরজা, memory-র সীমা, পরীক্ষা করা image, আর পুরোনো version-এ ফেরার দ্রুত পথ।
