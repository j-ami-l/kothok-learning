# পাঠ 28: Cache, fact lookup, reranker

**ফিচার:** F4-5, F4-6 · 🧱 কোড আজই Kothok-এ আছে

## কী

তিনটা জিনিস, যা উত্তরকে দ্রুত বা ভালো করে:

| জিনিস | কী করে | কী বাঁচায় |
|---|---|---|
| **Cache** | একটা উত্তর মনে রাখে | পুরো মডেল call |
| **Fact lookup** | নির্দিষ্ট একটা fact পড়ে | পুরো মডেল call |
| **Reranker** | Chunk-গুলোকে আরও ভালো ক্রমে সাজায় | কিছুই না: 120 ms পর্যন্ত নেয়, কিন্তু উত্তর ভালো করে |

## কেন

মডেল বাদ দিলে voice-এ প্রায় 600 ms বাঁচে (মডেল, সাথে অপেক্ষার একটা অংশ)। কাস্টমাররা একই 20টা প্রশ্ন বারবার করে।

## ছবি

<!-- viz:28 -->

```
 question ─► exact cache ─► fact lookup ─► semantic cache ─► search ─► rerank? ─► LLM
              ~1 ms           ~5 ms          ~5 ms           10-20 ms    ≤120 ms    400 ms
              same words      price, hours   same meaning                skip if a
                                             (≥ 0.92)                    clear winner
```

## ধাপে ধাপে: cache

**সব কিছু ঠিক করে key।**

```
 kothok:ans:{workspace}:{release}:{hash of the clean question}
              │             │
              │             └─ new knowledge ─► new key ─► no old price
              └─ another shop ─► another key ─► no leak
```

*"কঠিন জিনিস মাত্র দুটো: নাম দেওয়া, আর cache কখন বাতিল হবে সেটা ঠিক করা।"* Key-তে release নম্বর থাকায় দ্বিতীয়টার বেশিরভাগ মিটে যায়: পুরোনো উত্তর আর কখনো চাওয়াই হয় না।

**Semantic cache।** "Delivery charge?" আর "Delivery cost?"-এর মানে একই। Vector তুলনা করুন, আর 0.92 থেকে মেনে নিন। সীমা বেশি কম হলে বিপদ: "ঢাকার **ভেতরে** charge" আর "ঢাকার **বাইরে** charge" খুব কাছাকাছি দুটো বাক্য, কিন্তু উত্তর আলাদা।

**আগের কথার জের ধরা প্রশ্ন cache এড়িয়ে যায়।** আগের চ্যাট ছাড়া "আর বাইরে?"-র কোনো মানে নেই।

## এখানেই চেষ্টা করুন

<!-- viz:28-cache -->

## ধাপে ধাপে: fact lookup

উদ্দেশ্য (delivery charge) আর জায়গা (ভেতরে না বাইরে) বের করুন, তারপর একটা অনুমোদিত সারি পড়ুন।

**যে bug এটা শেখায় (issue 74)।** প্রশ্ন ছিল `Dhaka baire delivery charge` (ঢাকার বাইরে)। Lookup দেখল "Dhaka" আর "delivery charge", আর উত্তর দিল **60**, *ভেতরের* দাম। দ্রুত, আত্মবিশ্বাসী, ভুল উত্তর।

সমাধান: `baire` / `বাইরে`-র মতো শব্দ থাকলে "ভেতরের" fact বাদ। আর নিয়ম: **একটুও সন্দেহ থাকলে কিছুই ফেরত দিও না**, search আর মডেলকে করতে দাও। Shortcut না-ও থাকতে পারে, কিন্তু ভুল হতে পারে না।

## ধাপে ধাপে: reranker

Search দ্রুত কিন্তু মোটা দাগের। Reranker প্রশ্ন আর chunk *একসাথে* পড়ে আরও ভালো ক্রম দেয়। এটা ধীর, তাই:

1. সেরা chunk স্পষ্টভাবে সেরা হলে (দ্বিতীয়টার 1.5 গুণ) **বাদ দিন**।
2. **সময়ের সীমা** 120 ms। দেরি হলে আগের ক্রমটাই নিন।

```python
try:
    return await asyncio.wait_for(rerank(...), timeout=0.120)
except TimeoutError:
    return original_order
```

এই ধারার নাম *graceful degradation*: দেরির চেয়ে একটু খারাপ ভালো ([ADR-0012](../../../../kothok/docs/03-decisions/adr/0012-reranker-with-skip-and-timeout.md))।

## Kothok-এ কোথায়

[cache.py](../../../../kothok/backend/app/modules/answer_engine/cache.py) · [facts_lookup.py](../../../../kothok/backend/app/modules/answer_engine/facts_lookup.py) · [rerank.py](../../../../kothok/backend/app/modules/answer_engine/rerank.py) · [test_cache_and_fact_lookup.py](../../../../kothok/backend/tests/test_cache_and_fact_lookup.py)

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-28 -->

## অনুশীলন: lab `cache` আর mini ধাপ 5

- 🟢 `cache_key` · 🟡 `fact_answer` · 🔴 `clear_winner`

```bash
python3 practice/check.py cache
```

- 🟡 mini-kothok-এ `ask.py` দিয়ে একই প্রশ্ন দুবার করুন। `grounded` আর `cache_hit` তুলনা করুন। Key-গুলো দেখুন: `docker compose exec redis redis-cli --scan --pattern 'mini:ans:*'`
- 🔴 [cache.py](../../../mini-kothok/app/cache.py)-তে `key()` থেকে `{release}` সরান। একটা দাম বদলান, publish করুন, আর জিজ্ঞেস করুন। পুরোনো দামটা পেলেন? আগের মতো করে দিন।

## নিজেকে যাচাই করুন

<details><summary>শুধু পুরোপুরি শেষ হওয়া উত্তরই cache করি কেন?</summary>

কাস্টমার মাঝখানে চলে গেলে আধখানা বাক্য জমা হতো, আর এক ঘণ্টা ধরে সবাইকে সেটাই দেওয়া হতো।
</details>

## সারাংশ

Cache করুন workspace আর release ধরে। Fact lookup হয় নিখুঁত, নয় চুপ। Reranker সময়মতো এলে তবেই কাজে লাগে। দ্রুত ভালো, কিন্তু দ্রুত আর ভুল হলো সবচেয়ে খারাপ ফল।

**শূন্য থেকে গভীরে:** [গাইড 8: Redis আর arq, শূন্য থেকে গভীর](../../guides/g08-redis-arq.md)
