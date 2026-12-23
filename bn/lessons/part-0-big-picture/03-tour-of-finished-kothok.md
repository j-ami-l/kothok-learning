# পাঠ 03: সম্পূর্ণ Kothok ঘুরে দেখা

**ফিচার:** সব · 📐 ডিজাইন থেকে শেখানো

## কী

**সম্পূর্ণ** প্রোডাক্টের ভেতর দিয়ে একবার হাঁটা: F0 থেকে F12 প্রতিটা ফিচার, তথ্য যে পথে চলে সেই ক্রমে। এখনই খুঁটিনাটি বুঝতে হবে না। দরকার শুধু মানচিত্রটা।

## কেন

পরে যখন ছোট একটা অংশ শিখবেন, তখন জানবেন সেটা কোথায় বসে।

## ছবি

```
        KNOWLEDGE IN                    ANSWERS OUT                 CUSTOMERS
 ┌──────────────────────────┐   ┌──────────────────────┐   ┌──────────────────────┐
 │ F2 sources: site, files  │   │ F4 answer engine     │   │ F8 chat widget       │
 │ F3 facts, approval,      ├──►│ F5 agent versions    ├──►│ F9 voice             │
 │    releases              │   └─────────┬────────────┘   │ F10 conversations,   │
 └────────────▲─────────────┘             │                │     handoff          │
              │                 ┌─────────▼────────────┐   └──────────┬───────────┘
              │                 │ VERIFICATION         │              │ unanswered
              │                 │ F6 pretend callers   │              │ questions
              │                 │ F7 grades, score     │              │
              │                 │ F11 Bangla benchmark │              │
              │                 └──────────────────────┘              │
              └───────── F12 website changed ◄────────────────────────┘

 Under everything:  F0 foundation (Docker, database, CI)   F1 sign-in and workspaces
```

## ধাপে ধাপে: এক লাইনে প্রতিটা ফিচার

| ফিচার | কী করে | পাঠ |
|---|---|---|
| F0 ভিত্তি | Docker, database, API-র কাঠামো, CI, প্রথম সরু টুকরো | 07 থেকে 13, 40 |
| F1 সাইন ইন, workspace | Google লগইন, ভূমিকা owner / staff / reviewer | 14 |
| F2 Source | ফাইল আর ওয়েবসাইট ঢোকে; পরিষ্কার chunk বের হয় | 15 থেকে 19 |
| F3 Fact আর অনুমোদন | Fact, ফাঁক আর বিরোধ খোঁজে; মানুষ অনুমোদন দেয়; নম্বর দেওয়া release | 20, 21 |
| F4 Answer Engine | প্রমাণ খুঁজে উত্তর দেয়, নইলে বলে "নিশ্চিত নই" | 22 থেকে 24, 26 থেকে 28 |
| F5 Agent builder | নাম, কথার ধরন, নিয়ম, version, publish, ফিরিয়ে আনা | 25 |
| F6 Test suite | প্রশ্ন বানায় আর নকল কাস্টমার সাজে | 30 |
| F7 Grading | উত্তরে নম্বর দেয়, Readiness Score, gate, রিপোর্ট | 31, 32 |
| F8 Widget | দোকানের ওয়েবসাইটে এক লাইন কোড | 34, 35 |
| F9 Voice | কথা ঢোকে, কথা বের হয়, প্রায় 1.2 থেকে 1.4 সেকেন্ডে | 36, 37 |
| F10 Conversation | চ্যাট জমা রাখে, মানুষ ডাকে, উত্তর না পাওয়া প্রশ্ন জড়ো করে | 38 |
| F11 Benchmark | আন্দাজে নয়, বাংলা পরীক্ষা নিয়ে AI মডেল বাছাই | 29 |
| F12 Monitoring | ওয়েবসাইটের বদল ধরে, অনুমোদন, আবার test, publish | 39 |
| REL Release | মহড়া, deploy, backup, load test | 43, 44 |

## মালিক কী দেখে

Dashboard-এ এই পাতাগুলো আছে: **sources, facts, agent, tests, conversations, handoffs, settings**। এগুলো ছবির ক্রমেই সাজানো। এটা কাকতালীয় নয়: মেনুটাই মালিককে কাজের ধারা শেখায়।

## চারটা প্রোগ্রাম, একটাই কোড

Backend **একটাই** Python package, যেটা চারভাবে চালু হয়:

| প্রোগ্রাম | কাজ | গতি |
|---|---|---|
| `api` | Dashboard আর চ্যাট | দ্রুত |
| `voice-agent` | সরাসরি কল | সবচেয়ে দ্রুত |
| `worker` | Crawl, ফাইল পড়া, test, grading | ধীর হলেও চলে |
| `scheduler` | রাতের backup আর পরিষ্কার | কেউ অপেক্ষা করে না |

এগুলো আলাদা, যাতে বড় কোনো test চলার জন্য কলের মানুষটাকে কখনো অপেক্ষা করতে না হয়।

## Kothok-এ কোথায়

- ID সহ সব ফিচার: [feature-plan.md](../../../../kothok/docs/00-overview/feature-plan.md)
- স্থাপত্যের ছবি: [architecture.md §4](../../../../kothok/docs/02-architecture/architecture.md)
- কোনটার কোড আছে: [syllabus](../../../SYLLABUS.md)-এ `🧱` খুঁজুন

## অনুশীলন

- 🟢 টেবিলটা ঢেকে রাখুন। বলুন F3, F7 আর F12 কী করে।
- 🟡 মন থেকে ছবিটা আঁকুন। মিলিয়ে দেখুন। কোন তীরটা ভুলে গেছেন?
- 🔴 মালিক দাম 60 থেকে 70 করল। কাস্টমার "70" শোনার আগে কোন কোন ফিচারকে কাজ করতে হবে, সব লিখুন।

<details><summary>🔴-এর উত্তর</summary>

F12 বদলটা ধরে → F3 অনুমোদন আর নতুন release → F5 নতুন agent version → F6 test চালানো → F7 score আর gate → মালিক F5-এ publish করে → F4 নতুন release থেকে উত্তর দেয় → F8/F9 সেটা পৌঁছে দেয়। F4-এর cache যেন পুরোনো "60" না দেয়।
</details>

## নিজেকে যাচাই করুন

<details><summary>F11 (benchmark) আদৌ দরকার কেন?</summary>

মডেল কোম্পানিগুলো ইংরেজির নম্বর প্রকাশ করে। Kothok-এর জানা দরকার, ফোন লাইনে "Dhaka te delivery koto?" কে বোঝে।
</details>

## সারাংশ

জ্ঞান ঢোকে (F2, F3), উত্তর বের হয় (F4, F5), সেগুলো প্রমাণিত হয় (F6, F7, F11), কাস্টমার ব্যবহার করে (F8 থেকে F10), আর কিছু বদলালে চক্র আবার শুরু হয় (F12)।
