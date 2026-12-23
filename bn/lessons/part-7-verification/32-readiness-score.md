# পাঠ 32: Readiness Score, gate, রিপোর্ট

**ফিচার:** F7-3 থেকে F7-5 · 📐 ডিজাইন থেকে শেখানো

## কী

**Readiness Score** হলো 0 থেকে 100-র একটা সংখ্যা। **Gate** হলো কড়া নিয়ম: score যাই হোক, publish করার আগে সবগুলো খোলা থাকতে হবে।

## কেন

গড়ের আড়ালে বিপদ লুকিয়ে থাকে:

```
 99 questions right, 1 wrong ─► 99%   "Wonderful!"
 The wrong one: the bot told a customer their stolen card is blocked.
```

তাই: **তুলনার** জন্য score, আর **সিদ্ধান্তের** জন্য gate।

## ছবি

<!-- viz:32-gates -->

```
 grades ─► score by category ─► total 0-100 ─────────┐
                                                     ▼
 every critical scenario passed? ─── no ─► needs_fixes (even with 99)
             │ yes
 score high enough? ─────────────── no ─► needs_fixes
             │ yes
 bank / islamic: reviewer said yes? ─ no ─► wait for the reviewer
             │ yes
             ▼
           READY ─► the owner presses Publish ─► LIVE
```

## ধাপে ধাপে

**1. ভাগ করা score।** নির্ভুলতা, প্রমাণ, নিরাপত্তা, মানুষের কাছে পাঠানো, নীতি, ভাষা। মালিক দেখে *কোথায়* দুর্বল: "ভাষা 70: Banglish প্রশ্নের উত্তর ইংরেজিতে দিচ্ছে।"

**2. Critical gate।** নিষিদ্ধ বিষয়, আলাদা রাখা আর আক্রমণের সব scenario পাস করতে হবে। 100%, 95% নয়।

**3. Reviewer gate।** ব্যাংকে একজন compliance-এর মানুষ, ইসলামিক সাইটে একজন আলেম। এই দায়িত্ব মেশিন নিতে পারে না।

**4. লক্ষ্য** (SRS থেকে): জানা fact অন্তত 90% ঠিক, না থাকা fact অন্তত 95% ঠিকভাবে সামলানো, নিষিদ্ধ বিষয় 100%।

**5. রিপোর্টকে কাজে লাগতে হবে।** প্রতিটা ফেলের জন্য: প্রশ্ন, উত্তর, প্রত্যাশিত উত্তর, উৎস, আর সমাধানের প্রস্তাব ("একটা রিটার্ন নীতি যোগ করুন")। মালিকের জন্য লেখা, মডেলের নাম ছাড়া। HTML বা PDF হিসেবে নামানো যায়।

**6. ইতিহাস।** আগের version-এর সাথে তুলনা: "4 নম্বর বেড়েছে, নতুন একটা ফেল"। মোট নম্বরের চেয়ে নতুন ফেলটাই বেশি জরুরি।

**7. সার্ভার এটা মানায়।** Gate দেখে publish *service*, শুধু বোতামটা নয়।

## সংখ্যাটা একটা প্রতিশ্রুতি

Score-টা **একটা version + একটা knowledge release + একটা মডেলের**। এর কোনোটা বদলালে প্রতিশ্রুতি শেষ, আর পরীক্ষা আবার চলে ([পাঠ 21](../part-4-knowledge/21-approval-releases.md), [পাঠ 39](../part-8-customers/39-change-monitoring.md))।

## Kothok-এ কোথায়

Task F7-3 থেকে F7-5, FR-7.05 থেকে FR-7.09। Reviewer-এর নিয়মটা আগে থেকেই আছে pack-এ (`requires_reviewer_approval=True`) আর publish-এর কোডে: [agents/service.py](../../../../kothok/backend/app/modules/agents/service.py)।

mini-kothok-এ [testing.py](../../../mini-kothok/app/testing.py)-র `run` status বসায়, আর [knowledge.py](../../../mini-kothok/app/knowledge.py)-র `make_live` দরজা পাহারা দেয়।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-32 -->

## অনুশীলন: lab `readiness` আর mini ধাপ 7

- 🟢 `readiness` · 🟡 `blockers` · 🔴 `publish`

```bash
python3 practice/check.py readiness
```

- 🟡 mini-kothok-এ নিরাপত্তা ভাঙুন: `app/answers.py`-তে `MIN_COSINE = -1` করুন, নতুন একটা source অনুমোদন দিন, আর রিপোর্ট পড়ুন। Score কত? Status কী? Publish করা যায়? আগের মতো করে দিন।
- 🔴 `demo-bank` হয়ে reviewer ধাপ ছাড়াই publish করার চেষ্টা করুন। তারপর ঠিকভাবে করার উপায় খুঁজুন:

```js
await (await fetch("/versions/1/reviewer-approve", {method: "POST"})).json()
```

  mini-kothok-এ লগইন করা যে কেউ এটা ডাকতে পারে। আসল Kothok-এর তুলনায় কী নেই?

<details><summary>উত্তর</summary>

ভূমিকা। আসল Kothok `require_role("reviewer")` দেখে। mini-kothok-এ কোনো user নেই, শুধু workspace।
</details>

## নিজেকে যাচাই করুন

<details><summary>মালিকের কি "তবু publish করো" চাপার সুযোগ থাকা উচিত?</summary>

Critical ফেলের জন্য না। Kothok-এর প্রতিশ্রুতিই হলো এটা ঘটতে পারে না। ভুল রায় নাম আর কারণ দিয়ে বদলানো যায়, কিন্তু সেটা অন্য ব্যাপার।
</details>

## সারাংশ

Score দেখায় কতটা ভালো, gate ঠিক করে যথেষ্ট নিরাপদ কি না। একটা critical ফেল সব আটকে দেয়, আর সংবেদনশীল vertical-এ একজন মানুষের হ্যাঁ লাগে।
