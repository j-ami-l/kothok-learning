# পাঠ 27: সমান্তরাল কাজ

**ফিচার:** F4-5 · 🧱 কোড আজই Kothok-এ আছে

## কী

Answer engine কয়েকজন সাহায্যকারীকে **একই সময়ে** জিজ্ঞেস করে, আর প্রথম ভালো উত্তরটা নেয়।

## কেন

একটার পর একটা করলে সব অপেক্ষা যোগ হয়। একসাথে করলে আপনি অপেক্ষা করেন শুধু সবচেয়ে ধীর যেটা সত্যিই দরকার, তার জন্য।

## ছবি

<!-- viz:27-race -->

```
 One after another                       Parallel
 cache  █ 1                              cache  █ 1 ── hit? stop everything else
 facts   ███ 5                           facts  ███ 5 ── hit? stop
 embed      ██████████ 20                embed  ██████████ 20
 search               ██████ 15          search           ██████ 15
 total: 41 ms                            total: 35 ms, or 1 ms with a cache hit
```

Search-এর embedding লাগে, তাই সে আগে শুরু করতে পারে না। যেখানে কেউ কারও ফলের জন্য বসে নেই, শুধু সেখানেই সমান্তরাল কাজ সম্ভব।

## ধাপে ধাপে

**1. সব শুরু করুন**, যারা একে অন্যের ওপর নির্ভর করে না: হুবহু cache, fact lookup, embedding।

**2. দেখুন বিশ্বাসের ক্রমে, পৌঁছানোর ক্রমে নয়।** আগে cache (আগেই যাচাই করা), তারপর fact (অনুমোদিত, নির্দিষ্ট), তারপর semantic cache, তারপর search আর মডেল। শুধু দ্রুততমটা নিলে ফল একেক দিন একেক রকম হতে পারত।

**3. যারা হেরেছে তাদের বাতিল করুন।** Cache-এ মিলে গেলে বাকিদের থামান। নইলে তারা database ব্যবহার করেই যাবে।

**4. সবসময় পরিষ্কার করুন**, error হলেও:

```python
search_task = asyncio.create_task(search(question))
try:
    hit = await cache.get(key)
    if hit:
        return hit
    return await search_task
finally:
    search_task.cancel()      # harmless when it has already finished
```

`finally` না থাকলে ব্যর্থ একটা request পেছনে চলমান task ফেলে রেখে যায়। একে বলে leak।

**5. সাহায্যকারী ব্যর্থ হলে সেটা একটা miss।** Redis বন্ধ থাকলে engine একটা সতর্কতা লিখে search দিয়ে চালিয়ে যায়। গতির জন্য রাখা জিনিস যেন কখনো উত্তর আটকে না দেয়।

**6. Voice আরও আগে শুরু করে।** কাস্টমার কথা বলতে বলতেই speech-to-text আধা তৈরি লেখা দেয়। Engine সেটা দিয়েই খোঁজা শুরু করে (*speculative* কাজ, মানে আগাম আন্দাজে করা)। শেষ লেখার মানে একই হলে search আগেই শেষ।

**7. Database-এ একবারই যাওয়া।** Hybrid search *একটা* SQL query, দুটো query আর Python-এ জোড়া দেওয়া নয়। প্রতিবার যেতে সময় লাগে, database দূরে হলে আরও বেশি।

## দাম

Cache-এ মিলে গেলে আগে শুরু করা embedding-টা ফেলে দিতে হয়। অপেক্ষা বাঁচাতে আমরা একটু CPU খরচ করি। ছোট সার্ভারে মেপে দেখুন, এই লেনদেন তখনও লাভজনক কি না ([ADR-0011](../../../../kothok/docs/03-decisions/adr/0011-parallel-answer-engine-cache-fact-lookup.md))।

## Kothok-এ কোথায়

[engine.py](../../../../kothok/backend/app/modules/answer_engine/engine.py)-তে `stream_answer`: পাঁচটা `create_task` call খুঁজুন। কোন দুটোকে embedding-এর জন্য অপেক্ষা করতেই হয়? তারপর `_cancel_tasks` খুঁজুন।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-27 -->

## অনুশীলন: lab `async` 🔴

`first_good`: প্রথম কাজের ফলটা জেতে, বাকিগুলো বাতিল হয়, আর ব্যর্থতা মানে "উত্তর নেই"।

```bash
python3 practice/check.py async
```

🔴 mini-kothok-এ Redis থামান (`docker compose stop redis`) আর একটা প্রশ্ন করুন। উত্তর আসে না! আসল Kothok এটাকে miss ধরে। [answers.py](../../../mini-kothok/app/answers.py)-তে `answer()` এমনভাবে ঠিক করুন যাতে নষ্ট cache শুধু একটা সতর্কতা হয়। পরীক্ষা করুন, তারপর `docker compose start redis` আর `docker compose restart worker`।

<details><summary>ইঙ্গিত</summary>

`cache.get`-কে `try/except` সহ ছোট একটা function-এ রাখুন, আর error হলে `None` ফেরত দিন। `cache.put`-এর জন্যও তাই। `chat.py`-র rate limit-ও Redis ব্যবহার করে: সেটাও কি error হলে খোলা থাকা উচিত? ভাবুন, তাতে কে খুশি হবে।
</details>

## নিজেকে যাচাই করুন

<details><summary>Search-এর সাথে সাথে LLM-ও শুরু করি না কেন?</summary>

তার input হিসেবে প্রমাণ লাগে। আর বেশিরভাগ খরচ ওখানেই: বাতিল করা প্রতিটা call-এও টাকা লাগতে পারে।
</details>

## সারাংশ

স্বাধীন কাজ একসাথে শুরু করুন, বিশ্বাস দেখে বাছুন, যা লাগবে না বাতিল করুন, আর `finally`-তে পরিষ্কার করুন। ব্যর্থ shortcut একটা miss, কাস্টমারের জন্য কখনো error নয়।
