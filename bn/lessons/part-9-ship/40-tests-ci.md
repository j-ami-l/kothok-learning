# পাঠ 40: Test আর CI

**ফিচার:** F0-3 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 16: শূন্য থেকে test: pytest আর Vitest](../../guides/g16-testing.md)

## কী

**Test** হলো এমন কোড, যা কোড যাচাই করে। **CI** (*Continuous Integration*) হলো একটা কম্পিউটার, যা প্রতিটা pull request-এর জন্য সব যাচাই চালায়।

## কেন

একটা জিনিস ঠিক করতে গিয়ে আরেকটা ভাঙেন। রোজ 300টা আচরণ হাতে দেখা কারও পক্ষে সম্ভব নয়। Test এক মিনিটেই পারে।

## ছবি

<!-- viz:40 -->

```
 few    ▲   end-to-end: browser clicks through everything     slow, breaks easily
        │   integration: API + real database                  the most valuable here
 many   ▼   unit: one function                                fast, exact

 you push ─► CI: lint ─► types ─► migrations ─► tests ─► build ─► green? ─► may merge
```

## ধাপে ধাপে

**1. একটা test-এর গঠন:** তৈরি করো, চালাও, মেলাও।

```python
def test_same_question_other_shop_gets_other_key():
    red = cache_key("red", 1, "charge?")       # act
    blue = cache_key("blue", 1, "charge?")
    assert red != blue                          # check
```

নামটাই নিয়মটা বলে। ফেল করলে কোড পড়ার আগেই জানেন কী ভেঙেছে।

**2. মডেলের জায়গায় নকল।** আসল মডেলে টাকা লাগে আর প্রতিবার অন্যভাবে উত্তর দেয়। নকলগুলো সবসময় একই উত্তর দেয়।

**3. আসল database।** RLS থাকে PostgreSQL-এর *ভেতরে*। নকল database আলাদা রাখার সব test পাস করত, কিন্তু কিছুই প্রমাণ হতো না। তাই CI আসল role script সহ আসল PostgreSQL চালু করে।

**4. Kothok-এ CI কী দেখে:**

| যাচাই | কী ধরে |
|---|---|
| ruff | লেখার ধরন, অব্যবহৃত কোড, সাধারণ ভুল |
| mypy / tsc | ভুল type |
| একটাই Alembic head | সমান্তরাল দুই migration |
| pytest, অন্তত 70% coverage | ভাঙা আচরণ |
| vitest, build | ভাঙা frontend |
| API client drift | Backend বদলেছে, type বদলায়নি |
| PR title | এলোমেলো ইতিহাস |

*Coverage* হলো কত ভাগ লাইন test চালায়। 100% coverage মানে "ঠিক" নয়: ফল কেউ না মেলালেও একটা লাইন চলতে পারে।

**5. নিয়মের test করুন, ভেতরের খুঁটিনাটির নয়।** "Blue red-এর source দেখতে পায় না" কোড নতুন করে লিখলেও সত্যি থাকে। "Function X function Y-কে ডাকে" অকারণে ভাঙে।

**6. একটা bug হয়ে যায় একটা test।** আগে এমন test লিখুন যা bug-টার জন্য ফেল করে, তারপর ঠিক করুন। Bug-টা আর চুপচাপ ফিরতে পারবে না। (`Dhaka baire delivery charge` এমনই একটা test।)

**7. Test-কে ফেল করতে পারতে হবে।** ইচ্ছে করে কোড ভাঙুন। Test তবু সবুজ থাকলে সে কিছুই যাচাই করছে না।

## Kothok-এ কোথায়

[backend-ci.yml](../../../../kothok/.github/workflows/backend-ci.yml) · [frontend-ci.yml](../../../../kothok/.github/workflows/frontend-ci.yml) · [test_rls_isolation.py](../../../../kothok/backend/tests/test_rls_isolation.py) · [test_reranker.py](../../../../kothok/backend/tests/test_reranker.py)

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-40 -->

## অনুশীলন: mini-র test

```bash
docker compose exec api python -m unittest discover -s tests
```

- 🟢 [test_mini.py](../../../mini-kothok/tests/test_mini.py) পড়ুন। চারটা নিয়ম নিজের ভাষায় লিখুন।
- 🟡 ইচ্ছে করে আলাদা রাখাটা ভাঙুন। Admin হয়ে চালান `docker compose exec db psql -U admin mini -c "ALTER TABLE source NO FORCE ROW LEVEL SECURITY; ALTER TABLE source DISABLE ROW LEVEL SECURITY"`। Test চালান। কোনটা ফেল করে? `ENABLE` আর `FORCE` দিয়ে আবার চালু করুন।
- 🔴 "বদলানো দাম publish-এর আগে দেখা যায় না" নিয়মটার জন্য একটা test লিখুন ([পাঠ 39](../part-8-customers/39-change-monitoring.md))।

Test ফাইল বদলালে `docker compose up -d --build api` দিয়ে আবার build করুন।

## নিজেকে যাচাই করুন

<details><summary>সব test সবুজ, তবু প্রোডাক্ট ভাঙা। কীভাবে?</summary>

প্রতিটা অংশ একা চলে, কিন্তু জোড়া লাগানো নেই। হারানো worker (PR 87) আর অব্যবহৃত vertical নিয়ম (PR 88) এমনই ছিল। অন্তত একটা test-কে পুরো পথ যেতে হবে।
</details>

## সারাংশ

Test নিয়ম পাহারা দেয়, CI সবার জন্য সেগুলো চালায়। মডেলের জন্য নকল, আলাদা রাখার জন্য আসল database। দেখে নিন test-টা ফেল করতে পারে কি না।

**শূন্য থেকে গভীরে:** [গাইড 16: শূন্য থেকে test: pytest আর Vitest](../../guides/g16-testing.md)
