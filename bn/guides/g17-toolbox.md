# গাইড 17: বাকি টুলগুলো, আর সবকিছুর মানচিত্র

**কার জন্য:** সবার · **অনুশীলন:** প্রতিটা টুল প্রজেক্টে খুঁজে বের করুন

## কী

Kothok-এর ছোট টুলগুলো, প্রতিটা কয়েক লাইনে, সহজ থেকে গভীর। আর শেষে একটা **মানচিত্র**: প্রজেক্টের প্রতিটা ধারণা, আর কোথায় শিখবেন।

## কেন

প্রজেক্টে অনেক নাম থাকে, যা কেউ বোঝায় না: uv, ruff, ONNX, structlog। সবগুলোতে পাকা হওয়ার দরকার নেই। জানতে হবে কোনটা **কিসের জন্য**, আর ভাঙলে কোথায় দেখবেন।

## ছবি

```
 write code ─► ruff, prettier (style) ─► mypy, tsc (types) ─► tests ─► image ─► Caddy ─► visitor
               uv, pnpm (install)                                       │
                                          structlog, Langfuse (see what happens inside)
```

## ডেভেলপারের টুল

**uv** Python-এর package বসায়, খুব দ্রুত। `pyproject.toml` বলে আমরা কী চাই, `uv.lock` বলে ঠিক কোন version। `uv sync --frozen` বসায় শুধু lock ফাইল যা বলে। *গভীর:* Dockerfile এই দুটো ফাইল কোডের **আগে** copy করে, যাতে Docker বসানো layer-টা রেখে দিতে পারে ([পাঠ 07](../lessons/part-2-docker/07-docker-basics.md))।

**pnpm** frontend-এর জন্য একই কাজ করে। প্রতিটা package disk-এ একবার রাখে আর প্রজেক্টে link দেয়। *গভীর:* একটা package শুধু নিজের তালিকায় লেখা জিনিসই ব্যবহার করতে পারে। তাই লুকানো dependency আগেই ধরা পড়ে।

**ruff** ভুল খোঁজে আর Python সাজায়। Kothok চালু রাখে `ASYNC` নিয়ম: `async def`-এর ভেতরে `time.sleep` দিলে ruff সতর্ক করে। এটাই [গাইড 4](g04-fastapi-speed.md)-এর ভুল, কিছু না চালিয়েই ধরা পড়ে। `# noqa: B008` মানে: "নিয়মটা জানি, এখানে খাটে না"।

**mypy** type hint যাচাই করে, Kothok-এ `strict`। TypeScript-এ সেটা করে **tsc**। **ESLint** আর **Prettier** হলো frontend-এর ruff।

**make** লম্বা কমান্ডের ছোট নাম দেয়। `make help` তালিকা দেখায় ([Makefile](../../../kothok/Makefile))।

**GitHub Actions** প্রতিটা pull request-এ এর সব চালায় ([পাঠ 40](../lessons/part-9-ship/40-tests-ci.md))।

## Backend-এর library

**httpx** `await` দিয়ে অন্য সার্ভারকে জিজ্ঞেস করে। *সহজ:* `await client.get(url, timeout=5)`। *মাঝারি:* অনেক request-এ একটা client রাখলে connection খোলা থাকে। *গভীর:* সবসময় সময়সীমা দিন, আর SSRF পাহারাদার ছাড়া অতিথির দেওয়া ঠিকানায় কখনো যাবেন না ([পাঠ 18](../lessons/part-4-knowledge/18-crawler.md))।

**structlog** log লেখে তথ্য হিসেবে, বাক্য হিসেবে নয়: `log.info("http_request", status_code=200, duration_ms=4.5)`। *গভীর:* অনেক request একসাথে চললেও `contextvars` প্রতিটা লাইনে নিজে থেকে request id বসায়। Log-এ কখনো password, cookie বা কাস্টমারের লেখা রাখবেন না।

**Authlib** Google দিয়ে login করায় ([পাঠ 14](../lessons/part-3-backend/14-auth.md))। নিজের login বানাবেন শুধু শেখার জন্য।

**aioboto3 আর S3.** S3 হলো ফাইল রাখার একটা ভাষা: একটা *bucket* আর একটা *key*, যেন তাক আর লেবেল। আমাদের সার্ভারে SeaweedFS এই ভাষায় কথা বলে। *মাঝারি:* **presigned URL** এমন link, যা কয়েক মিনিট চলে, তাই ব্রাউজার আমাদের API-র ভেতর দিয়ে না গিয়েই ফাইল পায়। *গভীর:* ফাইল আর তার database-এর সারি দুটো আলাদা সিস্টেম, মিলিত কোনো transaction নেই। তাই সারি জমা না হলে Kothok ফাইলটা আবার সরিয়ে দেয় ([পাঠ 15](../lessons/part-4-knowledge/15-uploads-storage.md))।

**pypdf, python-docx, trafilatura** PDF, Word আর ওয়েব পাতাকে লেখা বানায় ([পাঠ 17](../lessons/part-4-knowledge/17-parsing-bangla.md))।

**ONNX Runtime** শেখানো মডেল চালায়, শেখানোর বড় library ছাড়াই। ছোট, আর সাধারণ processor-এ দ্রুত। Kothok-এর পরিকল্পনায় এটা embedding-এর জন্য ([গাইড 10](g10-embeddings-pgvector.md))।

## Service

**Langfuse** প্রতিটা উত্তর দেখায় সময়রেখা হিসেবে: search 12 ms, মডেল 430 ms। *গভীর:* Kothok এটা পাঠায় উত্তরের **পরে**, পেছনে পেছনে। Langfuse না থাকলেও কোনো কাস্টমার টের পায় না।

**LiveKit** WebRTC দিয়ে সরাসরি শব্দ বয়ে নেয়। *সহজ:* একটা *room*, যেখানে কাস্টমার আর agent দেখা করে। *মাঝারি:* ব্রাউজার আমাদের API থেকে অল্প সময়ের একটা *token* পায়, গোপন key কখনো নয়। *গভীর:* UDP হারানো packet-এর অপেক্ষা না করে এগিয়ে যায়, কারণ দেরির শব্দ হারানো শব্দের চেয়ে খারাপ ([পাঠ 36](../lessons/part-8-customers/36-voice-pipeline.md))।

**Caddy** সবার সামনে দাঁড়ায় আর HTTPS বোঝে। Certificate নিজেই আনে, নিজেই নতুন করে ([পাঠ 43](../lessons/part-9-ship/43-deployment.md))।

**Preact আর Shadow DOM** chat-এর বাক্সটা ছোট রাখে, আর দোকানের পাতার সাজ থেকে বাঁচায় ([পাঠ 34](../lessons/part-8-customers/34-widget.md))।

## মানচিত্র: প্রতিটা ধারণা, আর কোথায় শিখবেন

| ধারণা | সহজ | গভীর |
|---|---|---|
| Request, response, status | [পাঠ 02](../lessons/part-0-big-picture/02-how-programs-talk.md) | [গাইড 2](g02-fastapi-zero.md) |
| Async, event loop, thread | [পাঠ 10](../lessons/part-3-backend/10-async.md) | [গাইড 4](g04-fastapi-speed.md) |
| Dependency, middleware, error | [পাঠ 11](../lessons/part-3-backend/11-request-path.md) | [গাইড 3](g03-fastapi-in-kothok.md) |
| তথ্য যাচাই | [পাঠ 11](../lessons/part-3-backend/11-request-path.md) | [গাইড 5](g05-pydantic.md) |
| SQL, index, transaction | [পাঠ 12](../lessons/part-3-backend/12-database-migrations.md) | [গাইড 6](g06-postgresql.md) |
| ORM, session, pool, migration | [পাঠ 12](../lessons/part-3-backend/12-database-migrations.md) | [গাইড 7](g07-sqlalchemy.md) |
| Tenant আর RLS | [পাঠ 13](../lessons/part-3-backend/13-tenant-isolation.md) | [গাইড 7](g07-sqlalchemy.md) |
| Session, OAuth, CSRF | [পাঠ 14](../lessons/part-3-backend/14-auth.md) | [পাঠ 41](../lessons/part-9-ship/41-security.md) |
| Queue, আবার চেষ্টা, cache | [পাঠ 16](../lessons/part-4-knowledge/16-background-jobs.md) | [গাইড 8](g08-redis-arq.md) |
| RAG, chunk, grounding | [গাইড 9](g09-rag-zero.md) | [পাঠ 23](../lessons/part-5-answers/23-grounded-answers.md) |
| Embedding, vector, HNSW | [পাঠ 22](../lessons/part-5-answers/22-hybrid-search.md) | [গাইড 10](g10-embeddings-pgvector.md) |
| Trigram, RRF, reranker | [পাঠ 22](../lessons/part-5-answers/22-hybrid-search.md) | [গাইড 11](g11-hybrid-search.md) |
| Prompt, token, injection | [পাঠ 23](../lessons/part-5-answers/23-grounded-answers.md) | [গাইড 12](g12-language-models.md) |
| Recall, MRR, সীমা | [পাঠ 29](../lessons/part-7-verification/29-benchmark.md) | [গাইড 13](g13-rag-quality.md) |
| Scenario, নম্বর দেওয়া, score | [পাঠ 30](../lessons/part-7-verification/30-test-callers.md) | [পাঠ 32](../lessons/part-7-verification/32-readiness-score.md) |
| Latency, p95, পাশাপাশি কাজ | [পাঠ 26](../lessons/part-6-latency/26-measuring.md) | [গভীরে 1](../deep-dives/d1-how-fast-is-the-api.md) |
| Load আর সীমা | [পাঠ 44](../lessons/part-9-ship/44-operations.md) | [গভীরে 2](../deep-dives/d2-many-people-at-once.md) |
| React, state, effect | [পাঠ 33](../lessons/part-8-customers/33-dashboard.md) | [গাইড 14](g14-typescript-react.md) |
| Next.js, ভাষা, hydration | [পাঠ 33](../lessons/part-8-customers/33-dashboard.md) | [গাইড 15](g15-nextjs.md) |
| পাতা load, bundle | [পাঠ 35](../lessons/part-8-customers/35-bundle-size.md) | [গভীরে 4](../deep-dives/d4-how-bundling-works.md) |
| Voice, WebRTC, পালা | [পাঠ 36](../lessons/part-8-customers/36-voice-pipeline.md) | [পাঠ 37](../lessons/part-8-customers/37-voice-turns.md), [গাইড 20](g20-voice.md) |
| Test আর CI | [পাঠ 40](../lessons/part-9-ship/40-tests-ci.md) | [গাইড 16](g16-testing.md) |
| Docker আর Compose | [পাঠ 07](../lessons/part-2-docker/07-docker-basics.md) | [গাইড 18](g18-docker.md) |
| API, database, cache আর worker একসাথে | [গাইড 19](g19-first-app.md) | [পাঠ 42](../lessons/part-9-ship/42-system-design.md) |
| Design-এর দলিল, ADR | [পাঠ 04](../lessons/part-1-planning/04-from-idea-to-issue.md) | [গভীরে 5](../deep-dives/d5-how-we-keep-the-design-documents.md) |
| System design, সব সংযোগ | [পাঠ 42](../lessons/part-9-ship/42-system-design.md) | [গভীরে 6](../deep-dives/d6-every-connection.md) |

প্রতিটা package কেন আছে, তার কারণ আছে [প্রতিটা dependency আর কেন](../../reference/dependencies.md) পাতায়।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g17 -->

## অনুশীলন

- 🟢 `kothok/`-এ `make help` চালান, আর প্রতিটা কমান্ড এক বাক্যে বোঝান।
- 🟡 Backend-এ `# noqa` দেওয়া একটা লাইন খুঁজুন। কোন নিয়ম বন্ধ, আর কারণটা কি ভালো?
- 🔴 একটা package বেছে মনে মনে সরিয়ে দিন। কোন ফাইলগুলো ভাঙে? নিজে কী লিখতেন, আর কত সময় লাগত?

## নিজেকে যাচাই করুন

<details><summary>Lock ফাইল commit করি কেন?</summary>

যাতে প্রতিটা ল্যাপটপ, CI আর সার্ভার হুবহু একই version বসায়। নইলে "আমার মেশিনে তো চলে" ফিরে আসে।
</details>
<details><summary>Langfuse-এ পৌঁছানো যাচ্ছে না। কাস্টমার কী টের পায়?</summary>

কিছুই না। সময়ের হিসাব উত্তরের পরে পেছনে পেছনে যায়।
</details>

## সারাংশ

প্রতিটা টুলের একটাই কাজ। কাজটা জানুন, কোথায় ব্যবহার হয় জানুন, আর দরকার হলে গভীরে শিখুন। পথ দেখাবে মানচিত্র।
