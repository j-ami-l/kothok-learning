# পাঠ 05: issue-র ক্রম, F0 থেকে v1.1

**ফিচার:** কাজের ধারা · 🧱 কোড আজই Kothok-এ আছে

## কী

Kothok-এ 64টা task আছে। এই পাঠে দেখবেন তাদের ক্রম, আর *কেন* সেই ক্রম।

## কেন

কিছু কাজকে অপেক্ষা করতেই হয়: chunk তৈরি হওয়ার আগে chunk-এ search করা যায় না। ক্রম ভুল হলে মানুষ বসে থাকে, অথবা এমন জিনিসের ওপর বানায় যেটা পরের সপ্তাহেই বদলে যাবে।

## ছবি

```
 F0 foundation ──► F1 sign-in ─────────────────────────────► F8 widget ──► F9 voice ──► REL
      │                                                        ▲
      ├──► F2 sources ──► F3 facts + releases ──► F12 changes  │
      ├──► F4 answer engine ───────────────────────────────────┤
      ├──► F5 agent builder ──► F6 tests ──► F7 grading ───────┘
      └──► F11 benchmark (runs beside everything)
```

## ধাপে ধাপে: এই ক্রমের পেছনের পাঁচটা ভাবনা

**1. আগে ভিত্তি (F0)।** Docker, database, CI আর API-র কাঠামো। এগুলো সবার লাগে।

**2. শুরুতেই একটা সরু টুকরো (F0-10)।** কোনো ফিচার আসল হওয়ার আগেই একটা প্রশ্ন ব্রাউজার থেকে API হয়ে ফিরে আসে। সব অংশ নকল, কিন্তু **জোড়া লাগানো**।

```
 Thick layers (bad):   all database ─► all backend ─► all frontend ─► it does not fit!
 Thin slice (good):    one tiny path through all layers ─► then make each part real
```

**3. আগে চুক্তি।** একটা ফিচারের প্রথম task (F3-1, F6-1, F10-1) হলো design আর API-র গঠন। এরপর দুজন মানুষ একই গঠন ধরে একসাথে কাজ করতে পারে।

**4. Stub।** *Stub* হলো এমন নকল যার গঠনটা ঠিক। `current_knowledge_release` function আজ শুধু `1` ফেরত দেয়, তাই F4-কে F3-এর জন্য বসে থাকতে হয়নি।

**5. আগে ঠিক, তারপর মাপা, তারপর দ্রুত।** F4-3 উত্তর দেয়, F4-4 মাপে, F4-5 আর F4-6 দ্রুত করে।

## কে কী করে

| মানুষ | এলাকা | ফিচার |
|---|---|---|
| A | তথ্য আর অবকাঠামো | F2, F3, F10, F12, deployment |
| B | চলমান অংশ আর নিরাপত্তা | F1, F4, F8 backend, F9 |
| C | Agent আর যাচাই | F5, F6, F7, F11, widget bundle |

## Critical path

**Critical path** হলো এমন task-এর সবচেয়ে লম্বা সারি, যেগুলো একটার পর একটা করতেই হবে। বেশি মানুষ দিয়েও এটা ছোট করা যায় না। Kothok-এর তালিকায় এতে আছে **21টা task**:

```
 F0-1 F0-2 F0-3 F0-5 F0-8 F0-10 ─► F5-1 F5-2 ─► F6-1 F6-2 F6-3 ─► F7-1 F7-2 F7-3
   ─► F8-1 F8-2 F8-3 ─► F9-2 ─► REL-3 REL-1 REL-2
```

একটা stub এটাকে কেটে ছোট করতে পারে: task list বলছে F8-1 শুরু হতে পারে "Ready চিহ্ন দেওয়া একটা seed version" দিয়ে। এই একটা বাক্যের জন্যই grading শেষ হওয়ার আগে widget শুরু করা যায়।

## Kothok-এ কোথায়

- [task-list.md](../../../../kothok/docs/00-overview/task-list.md): প্রতিটা task, দায়িত্ব, শেখার গভীরতা, কার পরে
- [team-lead-guide.md](../../../../kothok/docs/00-overview/team-lead-guide.md): সময় কম পড়লে আগে কী বাদ যাবে
- Release-এর ধাপ: প্রতি সপ্তাহে `main`-এ tag, demo-র জন্য `v1.0`, P2-এর জন্য `v1.1`

## অনুশীলন: lab `issues`

[tasks.json](../../../practice/issues/tasks.json) ফাইলে আসল task আর তাদের নির্ভরতা আছে।

- 🟢 `can_start`: কোন task-গুলো এখনই শুরু করা যায়?
- 🟡 `build_order`: এমন একটা ক্রম যা কোনো নির্ভরতা ভাঙে না।
- 🔴 `longest_chain`: নিজে critical path খুঁজে বের করুন।

[exercise.py](../../../practice/issues/exercise.py) বদলান, তারপর:

```bash
python3 practice/check.py issues
```

## নিজেকে যাচাই করুন

<details><summary>F11-1 (benchmark-এর প্রশ্ন সংগ্রহ) এত আগে শুরু করা যায় কেন?</summary>

এতে আমাদের কোড লাগে না, লাগে শুধু প্রশ্ন আর সঠিক উত্তর। এর ফলটা (কোন মডেল?) পরে দরকার হবে, তাই আগে শুরু করলে একটা অপেক্ষা কমে যায়।
</details>
<details><summary>চতুর্থ একজন মানুষ যোগ দিল। প্রজেক্ট কি 25% আগে শেষ হবে?</summary>

না। Critical path একটার পর একটাই চলবে। নতুন মানুষ শুধু এর বাইরের task-এ সাহায্য করতে পারে, আর তারও শিখতে সময় লাগে।
</details>

## সারাংশ

ক্রম আসে নির্ভরতা থেকে। সরু টুকরো, চুক্তি আর stub থাকলে মানুষ একসাথে কাজ করতে পারে। সবচেয়ে আগে কবে শেষ হতে পারে, সেটা ঠিক করে critical path।
