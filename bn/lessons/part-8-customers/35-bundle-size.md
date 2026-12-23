# পাঠ 35: Bundle size আর Shadow DOM

**ফিচার:** F8-3 · 📐 ডিজাইন থেকে শেখানো

## কী

**Bundle size** মানে দর্শককে কতটা JavaScript নামাতে হয়। **Shadow DOM** একটা দেয়াল, যা আমাদের style আর দোকানের style আলাদা রাখে।

## কেন

দোকানের দর্শক আমাদের widget চায়নি। ধীর ফোনে প্রতি বাড়তি 100 KB *দোকানের নিজের পাতাকে* দেরি করায়, আর মালিক তখন আমাদের widget তুলে ফেলে।

```
 At 1.6 megabit/s (a weak mobile connection):
   50 KB   ██                         0.26 s
  500 KB   ██████████████████████     2.6 s   + time to read and run the code
```

**নিয়ম (NFR-P-08):** voice শুরুর আগে gzip-এর পর সবচেয়ে বেশি **50 KB**। CI এটা মাপে, আর বেশি হলে ফেল করে।

## ছবি: যা লাগবে শুধু তা-ই আনুন

<!-- viz:35-budget -->

```
 page opens      ─► agent.js, small: button + chat     (≤ 50 KB)
 click "Chat"    ─► open the WebSocket
 click "Call"    ─► import("livekit-client")           (big, only now)
```

## ধাপে ধাপে: আকার

**1. React-এর বদলে Preact।** Component লেখার ধরন একই। DOM অংশ সহ React প্রায় দশগুণ বড়।

**2. Minify।** ফাঁকা জায়গা বাদ, নাম ছোট। তারপর **gzip** পথের জন্য বারবার আসা লেখা চেপে ছোট করে।

**3. Tree shaking।** যে function কেউ ব্যবহার করে না, build tool সেটা ফেলে দেয়, যদি আপনি নির্দিষ্ট করে আনেন: `import { x } from "lib"`।

**4. Code splitting।** `await import("./voice")` দ্বিতীয় একটা ফাইল বানায়, যেটা এই লাইন চললে তবেই আসে। বেশিরভাগ দর্শক কল করে না, তাই তারা এর দামও দেয় না।

**5. ভেতরে দেখুন।** *Bundle analyser* প্রতিটা library-কে একটা বাক্স হিসেবে আঁকে। প্রায়ই দেখা যায় ভুলে যাওয়া একটা library-ই অর্ধেক।

**6. CI-তে পাহারা দিন।** আকার বাড়ে ধীরে ধীরে, একবারে 2 KB করে। শুধু কড়া একটা সীমাই সেটা থামায়।

## ধাপে ধাপে: Shadow DOM

দোকানের CSS এমন হতে পারে: `button { background: red !important }`। টিকে থাকার তিন উপায়:

| উপায় | ভালো | খারাপ |
|---|---|---|
| পাতায় সাধারণ HTML | সহজ | তাদের CSS আমাদের বক্স নষ্ট করে, আমাদেরটা তাদের পাতা |
| iframe | সবচেয়ে শক্ত দেয়াল | আকার বদলানো কঠিন, microphone-এর অনুমতি আরও কঠিন |
| **Shadow DOM** | CSS-এর জন্য দেয়াল, তবু একই পাতা | Font-এর মতো উত্তরাধিকারে পাওয়া জিনিস নতুন করে বসাতে হয় |

```js
const root = host.attachShadow({ mode: "closed" });
root.innerHTML = `<style>button { ... }</style> ...`;
```

বাইরের style ভেতরে আসে না, ভেতরের style বাইরে যায় না। আমরা পরীক্ষা করেছি: demo সাইট `!important` দিয়ে তার সব লেখা আর বোতাম লাল করে দেয়, আর আমাদের বোতাম ধূসরই ছিল।

এটা *style*-এর দেয়াল, নিরাপত্তার নয়।

## Kothok-এ কোথায়

Task F8-3; [SRS](../../../../kothok/docs/01-requirements/srs.md)-এ NFR-P-08 আর NFR-P-09; [ADR-0021](../../../../kothok/docs/03-decisions/adr/0021-widget-preact-shadow-dom.md)।

mini-kothok-এর [widget.js](../../../mini-kothok/app/static/widget.js) সাধারণ JavaScript: gzip-এর পর প্রায় **1.4 KB**। এতে বোঝা যায় মূল ভাবনাটা কত ছোট।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-35 -->

## অনুশীলন: lab `bundle`

- 🟢 `gzip_kb` · 🟡 `download_ms` · 🔴 `first_load`

```bash
python3 practice/check.py bundle
```

- 🟡 আমাদেরটা মাপুন: `curl -s localhost:8100/widget.js | wc -c`, তারপর `curl -s localhost:8100/widget.js | gzip -9 | wc -c`।
- 🔴 `demo-site/index.html`-এ যোগ করুন `* { font-size: 40px !important }`। আমাদের বক্স কি সুরক্ষিত? তারপর `widget.js`-এ shadow root-এর বদলে সাধারণ `host` element বসিয়ে আবার দেখুন। দুটোই আগের মতো করে দিন।

## নিজেকে যাচাই করুন

<details><summary>100 KB-র ছবি কি 100 KB JavaScript-এর মতোই খারাপ?</summary>

না। দুটোই নামাতে হয়, কিন্তু JavaScript-কে পড়তে, compile করতে আর চালাতেও হয়, আর ততক্ষণ পাতা জমে থাকতে পারে।
</details>

## সারাংশ

কম পাঠান, দেরিতে পাঠান, আর সীমা পাহারা দিক CI। Shadow DOM দোকানের design আর আমাদেরটা আলাদা রাখে।
