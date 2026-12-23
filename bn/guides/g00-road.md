# গাইড 0: নতুনদের পথ

**কার জন্য:** FastAPI, database, Redis বা Docker যাঁর কাছে নতুন · **এখান থেকে শুরু করুন**

## কী

পুরো কোর্সের ভেতর দিয়ে একটাই পথ। এখানে **পাঠ** (Kothok কীভাবে কাজ করে) আর **টুলের গাইড** (FastAPI, PostgreSQL, Redis আর Docker কীভাবে কাজ করে) মেশানো, যাতে প্রতিটা টুল দরকারের ঠিক আগে আসে।

## কেন

পাঠগুলো চলে প্রোডাক্টের সাথে, গাইডগুলো চলে টুলের সাথে। আগে সব পাঠ পড়লে টুল চেনার আগেই তার দেখা পাবেন। আগে সব গাইড পড়লে টুল শিখবেন, কিন্তু কীসের জন্য তা জানবেন না। এই পথ ঠিক ক্রমে দুটোর মাঝে যাওয়া-আসা করে।

## ছবি

<!-- viz:g00-road -->

## কীভাবে হাঁটবেন

- ওপর থেকে নিচে যান। পর্ব 2 বাদ দেবেন না: পরের সবকিছু তার ওপর দাঁড়িয়ে।
- প্রতিটা গাইডে তিনটা ধাপ। **এখন ধাপ 1 আর 2 পড়ুন।** পুরো পথ একবার শেষ হলে ধাপ 3-এ ফিরুন। ধাপ 3 কঠিন লাগলে সমস্যা নেই।
- একটা পাতা তখনই শেষ, যখন সহজ কথায় **মুখে বোঝাতে** পারেন, শুধু পড়লে নয়।
- ফোঁটা দেওয়া শব্দে চাপ দিলে তার মানে দেখায়।
- 20 মিনিটের বেশি আটকে গেলেন? কী আশা করেছিলেন আর কী দেখলেন লিখুন, [যখন কিছু ভাঙে](../../reference/troubleshooting.md) পাতাটা দেখুন, তারপর এগিয়ে যান। অনেক কিছু এক পাতা পরেই পরিষ্কার হয়।

## শুরুর আগে: terminal

*Terminal* হলো এমন জানালা, যেখানে click না করে কমান্ড লেখেন। আপনার শুধু এগুলো লাগবে:

| যা লেখেন | যা করে |
|---|---|
| `pwd` | আপনি কোন ফোল্ডারে আছেন দেখায় |
| `ls` | এখানকার ফাইল দেখায় |
| `cd first-app` | একটা ফোল্ডারে ঢোকে (`cd ..` দিয়ে বের হয়) |
| `cat main.py` | একটা ফাইল দেখায় |
| `Ctrl+C` | চলমান প্রোগ্রাম থামায় |
| ওপরের তীর | আগের কমান্ড ফিরিয়ে আনে |

প্রথম দিনেই নতুনরা যে তিনটা জিনিসের দেখা পান:

- কমান্ড কাজ করে **একটা ফোল্ডারে**। "No such file" মানে প্রায় সবসময়: আপনি অন্য ফোল্ডারে আছেন। `pwd` লিখুন।
- কোনো উত্তর না আসা প্রায়ই ভালো খবর। অনেক কমান্ড শুধু সমস্যা হলেই কথা বলে।
- Error পড়ুন **নিচ থেকে**। শেষ লাইনে সাধারণত সমস্যার নাম থাকে।

Docker ল্যাপটপকে খাটায়। এখন যা লাগে শুধু সেটাই চালু করুন, আর পরে `docker compose down` দিয়ে থামান (তথ্য থেকে যায়)।

## যে শব্দগুলো শুরুতেই আসে

| শব্দ | সহজ কথায় |
|---|---|
| Server | যে প্রোগ্রাম প্রশ্নের জন্য অপেক্ষা করে আর উত্তর দেয়। যে কম্পিউটারে সেটা চলে, তাকেও বলে |
| Client | যে জিজ্ঞেস করে: ব্রাউজার, ফোন, অন্য প্রোগ্রাম |
| Library, package | অন্য কারও লেখা কোড, যা আপনি ব্যবহার করেন |
| Framework | বড় একটা library, যা প্রোগ্রামকে তার গড়ন দেয়। আপনি অংশগুলো ভরেন |
| Port | কম্পিউটারের একটা দরজার নম্বর |
| Environment variable | বাইরে থেকে প্রোগ্রামকে দেওয়া setting, যেমন password |
| Log | প্রোগ্রামের ডায়েরি |
| Repository | যে ফোল্ডারের ইতিহাস Git মনে রাখে |

## পথ

### পর্ব 1: পুরোটা একবার দেখা

| পড়ুন | কীভাবে |
|---|---|
| [পাঠ 01: Kothok কী?](../lessons/part-0-big-picture/01-what-is-kothok.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 02: প্রোগ্রামরা কীভাবে কথা বলে](../lessons/part-0-big-picture/02-how-programs-talk.md) | `curl`-এর দুটো কমান্ড পরে করলেও চলবে |
| [পাঠ 03: সম্পূর্ণ Kothok ঘুরে দেখা](../lessons/part-0-big-picture/03-tour-of-finished-kothok.md) | শুধু মানচিত্রটা দেখুন, আবার ফিরবেন |

**এরপর আপনি** Kothok কী করে, আর API, database ও worker কী, তা বলতে পারবেন।

### পর্ব 2: চারটা মূল টুল

| পড়ুন | কীভাবে |
|---|---|
| [গাইড 18: Docker, শূন্য থেকে গভীর](g18-docker.md) | ধাপ 1 আর 2 |
| [পাঠ 07: Docker-এর গোড়ার কথা](../lessons/part-2-docker/07-docker-basics.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 08: Docker Compose](../lessons/part-2-docker/08-compose.md) | পড়ুন আর অনুশীলন করুন |
| [গাইড 1: Kothok-এর জন্য যতটুকু Python লাগে](g01-python.md) | ধাপ 1, তারপর ধীরে ধাপ 2 |
| [গাইড 2: শূন্য থেকে FastAPI](g02-fastapi-zero.md) | ধাপ 1 আর 2, lab `fastapi` পরে |
| [গাইড 6: PostgreSQL আর SQL, শূন্য থেকে গভীর](g06-postgresql.md) | ধাপ 1, আর ধাপ 2-এর transaction |
| [গাইড 8: Redis আর arq, শূন্য থেকে গভীর](g08-redis-arq.md) | ধাপ 1 |
| [গাইড 19: চার ধাপে নিজের প্রথম backend](g19-first-app.md) | **নিজে বানান**, চারটা ধাপই |

**এরপর আপনি** Docker দিয়ে প্রোগ্রাম চালু করতে, API লিখতে, আর database, cache ও worker কেন লাগে তা বলতে পারবেন।

### পর্ব 3: দল কীভাবে কাজ করে

| পড়ুন | কীভাবে |
|---|---|
| [পাঠ 04: ভাবনা থেকে issue](../lessons/part-1-planning/04-from-idea-to-issue.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 05: issue-র ক্রম, F0 থেকে v1.1](../lessons/part-1-planning/05-issue-sequence.md) | lab `issues` |
| [পাঠ 06: Git, ধাপে ধাপে](../lessons/part-1-planning/06-git.md) | Git খেলার মাঠ সহ |

**এরপর আপনি** একটা ভাবনাকে issue, branch আর commit বানাতে পারবেন।

### পর্ব 4: আসল backend

| পড়ুন | কীভাবে |
|---|---|
| [পাঠ 09: Kothok-এর Docker, লাইন ধরে ধরে](../lessons/part-2-docker/09-kothok-docker-tour.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 10: Async: না আটকে অপেক্ষা করা](../lessons/part-3-backend/10-async.md) | lab `async` |
| [গাইড 4: FastAPI কেন দ্রুত, আর কখন নয়](g04-fastapi-speed.md) | ধাপ 1 আর 2 |
| [পাঠ 11: একটা request-এর পথ](../lessons/part-3-backend/11-request-path.md) | পড়ুন আর অনুশীলন করুন |
| [গাইড 5: Pydantic, তথ্যের পাহারাদার](g05-pydantic.md) | পড়ুন আর অনুশীলন করুন |
| [গাইড 3: Kothok যেভাবে FastAPI ব্যবহার করে](g03-fastapi-in-kothok.md) | এবার lab `fastapi` করুন |
| [পাঠ 12: Database আর migration](../lessons/part-3-backend/12-database-migrations.md) | lab `database` |
| [গাইড 7: SQLAlchemy, asyncpg আর Alembic](g07-sqlalchemy.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 13: RLS দিয়ে দোকান আলাদা রাখা](../lessons/part-3-backend/13-tenant-isolation.md) | এই অংশের সবচেয়ে জরুরি পাঠ |
| [পাঠ 14: সাইন ইন, session, CSRF, ভূমিকা](../lessons/part-3-backend/14-auth.md) | lab `auth` |

**এরপর আপনি** একটা request-কে ব্রাউজার থেকে টেবিল পর্যন্ত অনুসরণ করতে, আর এক দোকান অন্য দোকানকে কেন দেখে না তা বোঝাতে পারবেন।

### পর্ব 5: জ্ঞান ভেতরে যায়

| পড়ুন | কীভাবে |
|---|---|
| [পাঠ 15: Upload আর ফাইল রাখা](../lessons/part-4-knowledge/15-uploads-storage.md) | lab `uploads` |
| [পাঠ 16: Background job](../lessons/part-4-knowledge/16-background-jobs.md) | lab `jobs` |
| [গাইড 8: Redis আর arq, শূন্য থেকে গভীর](g08-redis-arq.md) | ধাপ 2 আর 3 |
| [পাঠ 17: ফাইল পড়া আর বাংলা লেখা](../lessons/part-4-knowledge/17-parsing-bangla.md) | lab `bangla` |
| [পাঠ 18: Crawler আর SSRF guard](../lessons/part-4-knowledge/18-crawler.md) | lab `crawler` |
| [গাইড 9: শূন্য থেকে RAG](g09-rag-zero.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 19: Chunking](../lessons/part-4-knowledge/19-chunking.md) | lab `chunking` |
| [পাঠ 20: Fact: বের করা, কী নেই, কোথায় বিরোধ](../lessons/part-4-knowledge/20-facts.md) | lab `facts` |
| [পাঠ 21: অনুমোদন আর knowledge release](../lessons/part-4-knowledge/21-approval-releases.md) | lab `releases` |

**এরপর আপনি** ওয়েবসাইট কীভাবে ছোট ছোট অনুমোদিত জ্ঞানে বদলায়, তা বোঝাতে পারবেন।

### পর্ব 6: উত্তর বের হয়

| পড়ুন | কীভাবে |
|---|---|
| [গাইড 10: Embedding আর pgvector](g10-embeddings-pgvector.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 22: Hybrid search](../lessons/part-5-answers/22-hybrid-search.md) | lab `search` |
| [গাইড 11: যে search খুঁজে পায়: trigram, hybrid আর reranker](g11-hybrid-search.md) | পড়ুন আর অনুশীলন করুন |
| [গাইড 12: ভাষার মডেল আর prompt](g12-language-models.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 23: প্রমাণের ওপর উত্তর, আর "নিশ্চিত নই"](../lessons/part-5-answers/23-grounded-answers.md) | lab `prompt` |
| [পাঠ 24: চ্যাটে streaming](../lessons/part-5-answers/24-streaming-chat.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 25: Agent builder, pack আর version](../lessons/part-5-answers/25-agent-builder.md) | পড়ুন আর অনুশীলন করুন |

**এরপর আপনি** RAG কী, আর agent কেন "নিশ্চিত নই" বলে, তা বোঝাতে পারবেন।

### পর্ব 7: দ্রুত করা

| পড়ুন | কীভাবে |
|---|---|
| [পাঠ 26: আগে মাপুন: p50, p95, budget](../lessons/part-6-latency/26-measuring.md) | lab `latency` |
| [পাঠ 27: সমান্তরাল কাজ](../lessons/part-6-latency/27-parallel.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 28: Cache, fact lookup, reranker](../lessons/part-6-latency/28-cache-facts-rerank.md) | lab `cache` |
| [গভীরে 1: API কত দ্রুত?](../deep-dives/d1-how-fast-is-the-api.md) | পড়ুন আর অনুশীলন করুন |
| [গভীরে 2: একসাথে অনেক মানুষ (load)](../deep-dives/d2-many-people-at-once.md) | পড়ুন আর অনুশীলন করুন |

**এরপর আপনি** বদলানোর আগে মাপতে, আর সময় কোথায় যায় তা বলতে পারবেন।

### পর্ব 8: ঠিক যে, তার প্রমাণ

| পড়ুন | কীভাবে |
|---|---|
| [গাইড 16: শূন্য থেকে test: pytest আর Vitest](g16-testing.md) | ধাপ 1 আর 2 |
| [পাঠ 29: বাংলা benchmark: মডেল বাছাই](../lessons/part-7-verification/29-benchmark.md) | lab `benchmark` |
| [গাইড 13: আপনার RAG কি ভালো? মাপুন](g13-rag-quality.md) | lab `rag` |
| [পাঠ 30: Scenario আর নকল কাস্টমার](../lessons/part-7-verification/30-test-callers.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 31: উত্তরে নম্বর দেওয়া](../lessons/part-7-verification/31-grading.md) | lab `grading` |
| [পাঠ 32: Readiness Score, gate, রিপোর্ট](../lessons/part-7-verification/32-readiness-score.md) | lab `readiness` |

**এরপর আপনি** Readiness Score কী, আর খারাপ agent-কে কী আটকায়, তা বোঝাতে পারবেন।

### পর্ব 9: কাস্টমারের কাছে পৌঁছানো

| পড়ুন | কীভাবে |
|---|---|
| [গাইড 14: শূন্য থেকে TypeScript আর React](g14-typescript-react.md) | পড়ুন আর অনুশীলন করুন |
| [গাইড 15: Next.js, দুই ভাষা আর Tailwind](g15-nextjs.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 33: Dashboard: Next.js, bn/en, typed client](../lessons/part-8-customers/33-dashboard.md) | lab `i18n` |
| [গভীরে 3: একটা ওয়েব পাতা কীভাবে আসে](../deep-dives/d3-how-a-page-loads.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 34: চ্যাট widget](../lessons/part-8-customers/34-widget.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 35: Bundle size আর Shadow DOM](../lessons/part-8-customers/35-bundle-size.md) | lab `bundle` |
| [গভীরে 4: Bundling কীভাবে কাজ করে](../deep-dives/d4-how-bundling-works.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 36: Voice: শব্দ থেকে উত্তর, উত্তর থেকে শব্দ](../lessons/part-8-customers/36-voice-pipeline.md) | lab `voice` |
| [পাঠ 37: Voice-এর পালা, মাঝখানে কথা, token](../lessons/part-8-customers/37-voice-turns.md) | পড়ুন আর অনুশীলন করুন |
| [গাইড 20: Voice, শব্দ থেকে ফোনের মতো কথা](g20-voice.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 38: Conversation আর মানুষের কাছে পাঠানো](../lessons/part-8-customers/38-conversations-handoff.md) | lab `handoff` |
| [পাঠ 39: বদলের নজরদারি আর আবার পরীক্ষা](../lessons/part-8-customers/39-change-monitoring.md) | lab `changes` |

**এরপর আপনি** Click থেকে আঁকা পাতা পর্যন্ত কী ঘটে, তা বোঝাতে পারবেন।

### পর্ব 10: চালু করা, আর বড় করে ভাবা

| পড়ুন | কীভাবে |
|---|---|
| [পাঠ 40: Test আর CI](../lessons/part-9-ship/40-tests-ci.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 41: এক ছবিতে নিরাপত্তা](../lessons/part-9-ship/41-security.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 42: System design, সব একসাথে](../lessons/part-9-ship/42-system-design.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 43: Deployment: VPS, HTTPS, Vercel](../lessons/part-9-ship/43-deployment.md) | পড়ুন আর অনুশীলন করুন |
| [পাঠ 44: চালিয়ে রাখা: backup, load test, দুর্ঘটনা](../lessons/part-9-ship/44-operations.md) | পড়ুন আর অনুশীলন করুন |
| [গভীরে 5: Design-এর দলিল কীভাবে রাখি](../deep-dives/d5-how-we-keep-the-design-documents.md) | পড়ুন আর অনুশীলন করুন |
| [গভীরে 6: Kothok-এর প্রতিটা সংযোগ](../deep-dives/d6-every-connection.md) | পড়ুন আর অনুশীলন করুন |
| [গাইড 17: বাকি টুলগুলো, আর সবকিছুর মানচিত্র](g17-toolbox.md) | সব ধারণার মানচিত্র |
| [পাঠ 45: শেষ প্রজেক্ট](../lessons/part-9-ship/45-final-project.md) | আপনার নিজের feature |

**এরপর আপনি** নিজের একটা feature বানাতে, তার পক্ষে যুক্তি দিতে আর চালাতে পারবেন।

## কোন টুল কোথায় শেখানো হয়

| যা বুঝতে চাই | প্রথমে | তারপর | গভীরে |
|---|---|---|---|
| Docker | [গাইড 18: Docker, শূন্য থেকে গভীর](g18-docker.md) | [পাঠ 09: Kothok-এর Docker, লাইন ধরে ধরে](../lessons/part-2-docker/09-kothok-docker-tour.md) | গাইড 18-এর ধাপ 3 |
| FastAPI | [গাইড 2: শূন্য থেকে FastAPI](g02-fastapi-zero.md) | [গাইড 3: Kothok যেভাবে FastAPI ব্যবহার করে](g03-fastapi-in-kothok.md) | [গাইড 4: FastAPI কেন দ্রুত, আর কখন নয়](g04-fastapi-speed.md) |
| Database | [গাইড 6: PostgreSQL আর SQL, শূন্য থেকে গভীর](g06-postgresql.md) | [পাঠ 12: Database আর migration](../lessons/part-3-backend/12-database-migrations.md) | [পাঠ 13: RLS দিয়ে দোকান আলাদা রাখা](../lessons/part-3-backend/13-tenant-isolation.md) |
| Redis | [গাইড 8: Redis আর arq, শূন্য থেকে গভীর](g08-redis-arq.md) | [পাঠ 16: Background job](../lessons/part-4-knowledge/16-background-jobs.md) | [পাঠ 28: Cache, fact lookup, reranker](../lessons/part-6-latency/28-cache-facts-rerank.md) |
| চারটা একসাথে | [গাইড 19: চার ধাপে নিজের প্রথম backend](g19-first-app.md) | [পাঠ 11: একটা request-এর পথ](../lessons/part-3-backend/11-request-path.md) | [গভীরে 6: Kothok-এর প্রতিটা সংযোগ](../deep-dives/d6-every-connection.md) |

## নিজেকে যাচাই করুন

<details><summary>এগোনোর আগে কি পুরো গাইড শেষ করতেই হবে?</summary>

না। প্রথমবারের জন্য ধাপ 1 আর 2 যথেষ্ট। ধাপ 3 এমন প্রশ্নের উত্তর দেয়, যা আপনার মনে পরে আসবে।
</details>
<details><summary>আমি আগে থেকেই Docker জানি। বাদ দিতে পারি?</summary>

গাইডটা বাদ দিন, কিন্তু পাঠ 08 আর গাইড 19 করুন। তার চারটা ধাপ সহজ লাগলে আপনার কথাই ঠিক।
</details>

## সারাংশ

আগে পুরোটা দেখুন, তারপর চারটা টুল শিখে তা দিয়ে ছোট কিছু বানান, তারপর খোলা চোখে Kothok-এর ভেতর দিয়ে হাঁটুন। এখন ধাপ 1 আর 2, ধাপ 3 পরে।
