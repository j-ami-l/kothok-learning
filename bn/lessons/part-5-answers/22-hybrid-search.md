# পাঠ 22: Hybrid search

**ফিচার:** F4-1, F4-2 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 10: Embedding আর pgvector](../../guides/g10-embeddings-pgvector.md)

## কী

**Hybrid search** একই সময়ে দুভাবে ঠিক chunk খোঁজে, তারপর দুটো তালিকা জোড়া দেয়।

| উপায় | কিসে ভালো | কিসে খারাপ |
|---|---|---|
| **মানে ধরে** (vector) | "How long to get my parcel?" দিয়ে "Delivery takes 2 days" পায় | নির্দিষ্ট code আর নাম |
| **অক্ষর ধরে** (trigram) | "SKU-1250", বানান ভুল | আলাদা শব্দ, একই মানে |

## কেন

প্রমাণ যত ভালো, উত্তর তার চেয়ে ভালো হতে পারে না। Search ঠিক chunk-টা না পেলে কোনো মডেলই উত্তর বাঁচাতে পারবে না। বাংলায় এটা আরও কঠিন: কাস্টমারের কাছে `delivery`, `ডেলিভারি` আর `delivary` একই জিনিস।

## ছবি

<!-- viz:22 -->

```
            ┌─► by meaning ─► A B C ─┐
 question ──┤                        ├─► RRF joins ─► B A D ─► top 8 chunks
            └─► by letters ─► B D A ─┘
                 (one SQL query, one trip to the database)
```

## ধাপে ধাপে

**1. Embedding।** ছোট একটা মডেল লেখাকে সংখ্যার তালিকায় বদলায় (একটা *vector*)। কাছাকাছি মানের লেখার তালিকা প্রায় একই দিকে মুখ করে থাকে। এমন একটা মানচিত্র ভাবুন, যেখানে "দাম" আর "খরচ" প্রতিবেশী।

**2. দূরত্ব।** *Cosine similarity* কোণ মাপে: 1 মানে একই দিক, 0 মানে সম্পর্ক নেই।

**3. Trigram।** শব্দকে 3 অক্ষরের টুকরোয় কাটুন: `delivery` → `del eli liv ive ver ery`। বানান ভুল হলে শুধু কয়েকটা টুকরো নষ্ট হয়।

**4. RRF (Reciprocal Rank Fusion)।** দুই score-এর একক আলাদা, তাই যোগ করা যায় না। RRF দেখে শুধু প্রতিটা তালিকায় **কততম**:

```
 score = 1 / (60 + place in list 1)  +  1 / (60 + place in list 2)

 B: 1/62 + 1/61 = 0.0325    ◄ good in both lists: wins
 A: 1/61 + 1/63 = 0.0323
 D: only list 2: 1/62 = 0.0161
```

**5. ছাঁকনি search-এর ভেতরে।** Workspace, অনুমোদিত, release। এগুলো প্রতিটা তালিকার **ভেতরে** থাকতে হবে। পরে ছাঁকলে এমন হতে পারে যে সেরা 30টা নিলেন, তারপর 30টাই ফেলে দিলেন।

**6. নিখুঁত না মোটামুটি?** HNSW-এর মতো index লাখ লাখ vector-এ দ্রুত, কিন্তু কিছু বাদ পড়তে পারে। ছোট দোকানের chunk কয়েকশো। প্রতিটা দেখতে লাগে কয়েক millisecond, আর কিছুই বাদ পড়ে না। তাই Kothok-এর পরিকল্পনা: প্রতি workspace-এ প্রায় 20,000 chunk পর্যন্ত নিখুঁত search।

## এখানেই চেষ্টা করুন

<!-- viz:22-rrf -->

## জরুরি একটা ফাঁদ

> RRF বলে **ক্রম**; সেরাটা আদৌ **ভালো** কি না, সেটা বলে না।

দোকানকে helicopter নিয়ে জিজ্ঞেস করুন। তবু কিছু একটা প্রথম হবেই, score 0.0164। তাই সম্পূর্ণ engine-এর আসল মিলটাও লাগে, সাথে একটা ন্যূনতম সীমা। Kothok-এ এটা এখনও বাকি কাজ (`engine.py`-তে একটা `TODO`, benchmark-এর সংখ্যার অপেক্ষায়)। mini-kothok এটা এখনই করে।

## Kothok-এ কোথায়

[retrieval.sql](../../../../kothok/backend/app/modules/answer_engine/retrieval.sql): ওপর থেকে নিচে পড়ুন, চারটা অংশ: `vector_ranked`, `trgm_ranked`, `fused`, শেষে `SELECT` · [test_hybrid_search.py](../../../../kothok/backend/tests/test_hybrid_search.py) · [ADR-0010](../../../../kothok/docs/03-decisions/adr/0010-postgres-pgvector-trgm-exact-search.md)

প্রশ্নের embedding হয় **আমাদের নিজের সার্ভারে**, ছোট একটা মডেলে (10 থেকে 30 ms), internet দিয়ে নয় (80 থেকে 200 ms): [ADR-0013](../../../../kothok/docs/03-decisions/adr/0013-local-onnx-query-embedding.md)।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-22 -->

## অনুশীলন: lab `search` আর mini ধাপ 4

- 🟢 `similarity` · 🟡 `letter_match` · 🔴 `rrf`

```bash
python3 practice/check.py search
```

mini-kothok-এর embedding একটা **খেলনা**: সে শুধু অক্ষর দেখে। `mini-kothok` চালু রেখে সেই ফোল্ডারে একটা বাংলা লেখা আর একটা ইংরেজি প্রশ্নের score দেখুন:

```bash
docker compose exec api python -c "
from app import text
a, b = text.embed('ডেলিভারি চার্জ ৬০ টাকা'), text.embed('delivery cost?')
print(sum(x * y for x, y in zip(a, b)))"
```

Score প্রায় 0, যদিও মানে একই। আসল বহুভাষী মডেলের কাজ ঠিক এটাই।

🔴 `app/answers.py`-তে `MIN_COSINE` আর `MIN_LETTERS` 0 করে helicopter নিয়ে জিজ্ঞেস করুন। "নিশ্চিত নই"-এর কী হলো? আগের মতো করে দিন।

## নিজেকে যাচাই করুন

<details><summary>RRF সূত্রে 60 কেন?</summary>

এতে 1 নম্বর আর 2 নম্বরের পার্থক্য ছোট থাকে, তাই এক তালিকায় প্রথম হওয়ার চেয়ে দুই তালিকায় থাকার দাম বেশি হয়। 60 হলো মূল গবেষণাপত্র থেকে আসা প্রচলিত মান।
</details>
<details><summary>দলিল আর প্রশ্নে একই embedding মডেল লাগে। কেন?</summary>

প্রতিটা মডেল নিজের মানচিত্র আঁকে। দুই আলাদা মানচিত্রের অবস্থান তুলনা করা যায় না।
</details>

## সারাংশ

মানে ধরে আর অক্ষর ধরে খুঁজুন, স্থান দিয়ে জোড়া দিন, ভেতরেই ছাঁকুন। শুধু ক্রম যথেষ্ট নয়: "নিশ্চিত নই" বলতে পারার জন্য একটা ন্যূনতম মিলও লাগে।

**শূন্য থেকে গভীরে:** [গাইড 10: Embedding আর pgvector](../../guides/g10-embeddings-pgvector.md) · [গাইড 11: যে search খুঁজে পায়: trigram, hybrid আর reranker](../../guides/g11-hybrid-search.md)
