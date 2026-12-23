# পাঠ 44: চালিয়ে রাখা: backup, load test, দুর্ঘটনা

**ফিচার:** REL-2 থেকে REL-4 · 📐 ডিজাইন থেকে শেখানো

## কী

**Operations** মানে "online হয়ে গেছে"-র পরের সব কিছু: backup, নজর রাখা, load test, আর কিছু ভাঙলে ঠান্ডা মাথায় কাজ।

## কেন

এক সার্ভার মানে এক disk। তার খারাপ দিন *আসবেই*। প্রশ্ন শুধু, আপনি অনুশীলন করেছিলেন কি না।

## ছবি

<!-- viz:44 -->

```
 every night:  pg_dump + files ─► storage OUTSIDE the server ─► keep 7 daily, 4 weekly
 sometimes:    take a backup ─► restore into an empty place ─► compare ─► "it works"
 always:       health checks · p50/p95 · disk space · errors
```

## ধাপে ধাপে: backup

**1. সার্ভারের বাইরে।** একই disk-এর backup তার সাথেই মরে।

**2. কয়েকটা রাখুন।** সোমবার কেউ তথ্য মুছল আর আপনি টের পেলেন বৃহস্পতিবার, তখন গতকালের কপিতেও একই ফাঁক।

**3. যে backup কখনো ফেরত আনা হয়নি সেটা শুধু আশা।** আসল user আসার আগেই ফেরত আনার অনুশীলন করতে হবে (NFR-R-03)।

**4. দুটো সৎ প্রশ্ন:**

| প্রশ্ন | প্রতি রাতের backup থাকলে |
|---|---|
| কতটা তথ্য হারাতে পারি? (**RPO**) | এক দিন পর্যন্ত |
| কতক্ষণ বন্ধ থাকব? (**RTO**) | মহড়ায় মাপুন |

**5. Redis?** এর cache হারালেও চলে। অপেক্ষায় থাকা job থাকলে ভালো, আর আটকে যাওয়া source আবার শুরু করা যায়।

## মহড়া: backup নিন আর ফেরত আনুন

mini-kothok-এ:

```bash
bash backup-drill.sh
```

এটা database জমা করে, দ্বিতীয় একটা খালি database-এ ফেরত আনে, আর সংখ্যা মেলায়। [backup-drill.sh](../../../mini-kothok/backup-drill.sh) পড়ুন: মাত্র 25 লাইন।

## ধাপে ধাপে: load test (REL-2)

লক্ষ্য: একই সময়ে 10 চ্যাট আর 3 কল, latency-র লক্ষ্যগুলো তখনও ঠিক, সন্ধ্যার ব্যস্ত ঘণ্টাতেও।

1. বাস্তবের মতো প্রশ্ন পাঠান, একই প্রশ্ন নয় (নইলে cache-ই সব উত্তর দেবে)।
2. ধীরে বাড়ান: 1, 5, 10, 20।
3. p95, CPU আর memory দেখুন। রেখাটা কোথায় বেঁকে যায়?
4. ভাগ করা VPS-এ **CPU steal** দেখুন: একই machine-এর অন্য গ্রাহকরা আপনার যতটা সময় নিয়ে নেয়।

ফেল করলে: বড় সার্ভার, voice-এর আলাদা machine, বা সন্ধ্যায় কম test।

## ধাপে ধাপে: যখন ভাঙে

```
 1 Calm down, look: what exactly does the customer see? since when?
 2 What changed? (a deploy? a provider? a full disk?)
 3 Stop the pain first: roll back the version, switch the provider
 4 Then find the cause: follow the request id through the logs
 5 Write it down: what happened, why, what stops it next time. No blaming.
```

কাজের কমান্ড: `docker compose ps` · `docker compose logs --since 10m api` · `docker stats --no-stream` · `df -h`

## Health check

Health check-এর উত্তর দেওয়া উচিত: "এই প্রোগ্রাম কি তার কাজ করতে পারছে?" যে প্রোগ্রাম **শেষ** হয়ে যায়, Docker সেটা আবার চালু করে। যেটা আটকে থাকে, তাকে শুধু `unhealthy` চিহ্ন দেয়; Compose একা সেটাকে restart করে না। কাউকে, বা কোনো কিছুকে, নজর রাখতে হবে।

**এটা এখানে সত্যিই ঘটেছিল।** Redis কয়েক সেকেন্ডের জন্য থামানো হয়েছিল। ল্যাপটপে worker চলে একটা reload সহায়কের *ভেতরে*, যেটা ফাইল save করলে তাকে restart করে। Worker মরে গেল, কিন্তু সহায়কটা বেঁচে রইল। তাই Docker দেখল একটা জীবিত container, দেখাল `unhealthy`, আর কিছুই করল না। নতুন সব source `pending` হয়ে রইল। Production-এ কোনো সহায়ক নেই: worker শেষ হয়, Docker আবার চালু করে, আর কয়েক সেকেন্ড পরে job আবার চলে। একই কোড, আলাদা মোড়ক, আলাদা ফল।

## Kothok-এ কোথায়

[architecture §11.7](../../../../kothok/docs/02-architecture/architecture.md) · task REL-2, REL-3, REL-4 · [risk register](../../../../kothok/docs/risk-register.md)-এ ঝুঁকি R-15, R-19, R-20

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-44 -->

## অনুশীলন

- 🟢 মহড়াটা চালান। ফাইল কত বড়? কত সময় লাগল? (`time bash backup-drill.sh`)
- 🟡 আসল দুর্ঘটনা: `blue-shop`-এ একটা source যোগ করুন, মহড়া চালান, database থেকে source-টা মুছুন, আর backup থেকে শুধু ওই সারিটা ফিরিয়ে আনুন। (ইঙ্গিত: দ্বিতীয় একটা database-এ ফেরত আনুন, তারপর সেখান থেকে কপি করুন।)
- 🔴 [bench.py](../../../mini-kothok/bench.py) থেকে ছোট একটা load test লিখুন: একসাথে 1, 5 আর 10 connection, প্রতিবার নতুন প্রশ্ন। p50 আর p95-এর একটা টেবিল বানান। 10-এ থামুন, আপনার ল্যাপটপের অন্য কাজও আছে।

## নিজেকে যাচাই করুন

<details><summary>Backup সরাসরি চালু database-এর ওপর ফেরত আনি না কেন?</summary>

Backup-টা নষ্ট হলে দুটোই গেল। আর গত রাতের পরের সব কিছুও চলে যেত। আগে পাশে ফেরত আনুন, দেখুন, তারপর সিদ্ধান্ত নিন।
</details>

## সারাংশ

বাইরে backup রাখুন, ফেরত আনার অনুশীলন করুন, কাস্টমাররা করার আগেই load test করুন। বিপদে: আগে কষ্ট থামান, তারপর কারণ খুঁজুন, তারপর লিখে রাখুন।
