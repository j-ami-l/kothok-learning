# পাঠ 39: বদলের নজরদারি আর আবার পরীক্ষা

**ফিচার:** F12 · 📐 ডিজাইন থেকে শেখানো

## কী

দোকান তার ওয়েবসাইট বদলায়। Kothok টের পায়, পার্থক্য দেখায়, হ্যাঁ-এর জন্য অপেক্ষা করে, আবার পরীক্ষা নেয়, আর তারপরই চালু হয়।

## কেন

দুনিয়া বদলালে নিখুঁত agent-ও নিজে থেকেই ভুল হয়ে যায়। বেশিরভাগ chatbot প্রথম দিন ঠিক থাকে, আর 30তম দিনে কেউ দেখে না। **"যাচাই করা" কথাটা সত্যি থাকতে হবে।**

## ছবি

<!-- viz:39 -->

```
 re-crawl ─► hash same? ─ yes ─► stop (nothing to do)
                │ no
                ▼
        read, chunk, find facts (pending)
                ▼
        diff:  delivery  60 ─► 70        live agent still says 60,
                ▼                        with its own old release
        owner approves ─► release 8
                ▼
        candidate version 5 ─► test run ─► needs fixes? repair
                ▼ ready
        owner publishes ─► live says 70
```

## ধাপে ধাপে

**1. বদলানো পাতা সস্তায় খুঁজুন।** পরিষ্কার লেখার hash পুরোনোটার সাথে মেলান। 100 পাতার 98টাই এক: সেগুলো বাদ। *মূল লেখার* hash নিন, HTML-এর নয়, কারণ HTML প্রতিবার বদলায় (একটা ঘড়ি, একটা বিজ্ঞাপন)।

**2. লেখা নয়, fact দেখান।** 3 পাতা লেখার তুলনা কারও কাজে লাগে না। কাজে লাগে "Delivery charge: **60 → 70**, উৎস: Delivery পাতা"। তিন ধরন: বদলেছে, নতুন, নেই হয়ে গেছে।

**3. একজন মানুষ অনুমোদন দেয়।** "0 টাকা" দাম ওয়েবসাইটের ভুল হতে পারে, বা hack হওয়া পাতা।

**4. নতুন release আর একটা প্রার্থী version।** একই setting, নতুন জ্ঞান।

**5. পরীক্ষাগুলো আবার চালান।** শুধু একটা fact বদলালে সব কেন? কারণ নতুন একটা chunk *অন্য* প্রশ্নের search ফলও বদলে দিতে পারে।

**6. পুরোনো version চালু থাকে** পুরো সময়, তার পুরোনো জ্ঞান সহ। মালিক publish না করা পর্যন্ত কাস্টমার শোনে 60। একটু পুরোনো কিন্তু পরীক্ষা করা উত্তর, নতুন কিন্তু পরীক্ষা না করা উত্তরের চেয়ে ভালো।

**7. সতর্কঘণ্টা** বাজে, যদি score কমে বা critical কোনো scenario ফেল করে।

**8. Idempotent হোন।** আবার crawl করার job দুবার চলতে পারে। একই hash, তাই দ্বিতীয়বার কিছুই করে না।

## এখানে সব এক হয়

F2 (crawl, hash) · F3 (পার্থক্য, অনুমোদন, release) · F5 (version) · F6 আর F7 (test, gate) · F4 (search আর cache-এ release)। এই ছবিটা বোঝাতে পারলে আপনি Kothok বোঝেন।

## Kothok-এ কোথায়

Task F12-1, F12-2; [SRS](../../../../kothok/docs/01-requirements/srs.md)-এ FR-12.01 থেকে FR-12.07; [ADR-0026](../../../../kothok/docs/03-decisions/adr/0026-versioned-approved-knowledge.md)। প্রথম রূপ: একটা "এখন দেখো" বোতাম। পরে: নিজে নিজে, সময় ধরে।

mini-kothok-এ `PUT /sources/{id}` আবার-crawl-এর অভিনয় করে: [main.py](../../../mini-kothok/app/main.py)-তে `recheck_source`।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-39 -->

## অনুশীলন: lab `changes` আর mini ধাপ 9

- 🟢 `page_changed` · 🟡 `fact_diff` · 🔴 `next_step`

```bash
python3 practice/check.py changes
```

🟡 mini-kothok-এর ব্রাউজার console-এ (red-shop) পুরো চক্রটা চালান:

```js
const j = (m, u, b) => fetch(u, {method: m, headers: {"content-type": "application/json"}, body: b && JSON.stringify(b)}).then(r => r.json());
const s = await j("POST", "/sources", {title: "Eid", body: "Eid gift box: 500 taka"});
await j("PUT", `/sources/${s.id}`, {title: "Eid", body: "Eid gift box: 500 taka"});   // changed: false
```

অনুমোদন দিয়ে চালু করুন। তারপর `550 taka` দিয়ে আবার `PUT` করুন, আর Review তালিকায় "Changed" পড়ুন। Publish করার আগে আর পরে `Eid gift box?` জিজ্ঞেস করুন। শেষে পুরোনো version-এ ফিরে আবার জিজ্ঞেস করুন।

🔴 আবার crawl করার সময় একটা পাতা নেই (404)। তার fact-গুলো কি সাথে সাথে মুছে ফেলা উচিত? এমন একটা ওয়েবসাইটের কথা ভাবুন যেটা দশ মিনিটের জন্য বন্ধ।

## নিজেকে যাচাই করুন

<details><summary>মালিক বলছে: "দাম বদলেছে, পরীক্ষা ছাড়াই এখনই চালু চাই।" আপনি কী বলবেন?</summary>

পরীক্ষায় কয়েক মিনিট লাগে, আর সেটা নতুন ভুল থেকে বাঁচায়। পুরোনো উত্তরে এখনই ক্ষতি হলে মালিক source-টা মুছে দিতে পারে: সেটা সাথে সাথে সব version-এ কাজ করে, আর নতুন version তৈরি না হওয়া পর্যন্ত agent বলে "নিশ্চিত নই"।
</details>

## সারাংশ

টের পেতে hash, দেখাতে পার্থক্য, মানতে অনুমোদন, প্রমাণে test, বদলাতে publish। শেষ ধাপ পর্যন্ত কাস্টমার পুরোনো, পরীক্ষা করা version-ই পায়।
