# পাঠ 34: চ্যাট widget

**ফিচার:** F8-1, F8-2 · 📐 ডিজাইন থেকে শেখানো

## কী

**Widget** হলো *দোকানের নিজের* ওয়েবসাইটে বসা ছোট চ্যাট বক্স। মালিক এক লাইন কপি করে:

```html
<script src="https://cdn.example/agent.js" data-key="pk_x7..."></script>
```

## এটা কঠিন কেন?

আমাদের কোড চলে এমন পাতায়, যেটা আমাদের নয়। আমরা তাদের পাতা নষ্ট করব না, তারাও আমাদের নষ্ট করবে না, আর **সবাই আমাদের key পড়তে পারে**।

## ছবি

```
 shop.example (customer's browser)             Kothok
 ┌───────────────────────────┐
 │ shop page                 │   1 wss://api.../?key=pk_x7
 │   <script data-key=...>   │──────────────────────────► resolve_widget(key)
 │   ┌─ shadow root ──────┐  │                            Origin == allowed domain?
 │   │ chat box           │  │   2 accepted               under the rate limit?
 │   └────────────────────┘  │◄────────────────────────── live version?
 └───────────────────────────┘   3 words...
```

## ধাপে ধাপে

**1. Public key একটা নাম, password নয়।** এটা বলে "আমি রিমার দোকানের widget"। এটা দিয়ে ঠিক একটা কাজই করা যায়: চালু agent-কে প্রশ্ন করা।

**2. অনুমোদিত domain।** `Origin` header লেখে ব্রাউজার নিজে; ওয়েব পাতা এটা জাল করতে পারে না। তাই অন্য কোনো ওয়েবসাইট রিমার bot নিজের পাতায় বসিয়ে তার টাকা খরচ করতে পারে না।

কিন্তু একটা **প্রোগ্রাম** (ব্রাউজার নয়) যেকোনো Origin লিখতে পারে। তাই শুধু এই যাচাই যথেষ্ট নয়:

**3. Rate limit** Redis-এ: প্রতি connection-এ আর প্রতি widget-এ। `INCR key` আর `EXPIRE 60`-ই যথেষ্ট। দুটোই কেন? একজন অনেক connection খুলতে পারে; widget-এর সীমা সেটা থামায়।

**4. Tenant জানার আগে।** দর্শকের কোনো লগইন নেই। সরু দরজা `resolve_widget(public_key)` ফেরত দেয় শুধু workspace আর তার অনুমোদিত domain ([পাঠ 13](../part-3-backend/13-tenant-isolation.md))।

**5. শুধু চালু version।** Publish করা version নেই? বক্সটা ভদ্রভাবে সেটা জানায়। খসড়া কখনো কাস্টমারকে উত্তর দেয় না।

**6. Connection-এর জীবন।** ফোনের network চলে যায়। Widget 1, 2, 4... সেকেন্ড পরে আবার যুক্ত হয়, সাথে একটু এলোমেলো বাড়তি সময়। এলোমেলো কেন? নইলে আমাদের সার্ভার restart হওয়ার পর 1000 widget একই মুহূর্তে ফিরে আসত।

**7. নিরাপদ লেখা।** উত্তর বসানো হয় `textContent` দিয়ে, কখনো `innerHTML` নয়। নইলে `<img onerror=...>`-এর মতো লেখা দোকানের পাতায় কোড চালাতে পারত।

**8. সবাই যেন ব্যবহার করতে পারে।** Screen reader-এর জন্য label, keyboard দিয়ে চালানো, আর `aria-live`, যাতে নতুন উত্তর পড়ে শোনানো হয়।

## Kothok-এ কোথায়

Task F8-1, F8-2; [SRS](../../../../kothok/docs/01-requirements/srs.md)-এ FR-8.01 থেকে FR-8.07; [ADR-0021](../../../../kothok/docs/03-decisions/adr/0021-widget-preact-shadow-dom.md)। পরিকল্পিত ফোল্ডার `widget/`।

mini-kothok-এ: [widget.js](../../../mini-kothok/app/static/widget.js), [main.py](../../../mini-kothok/app/main.py)-তে `widget_chat`, [chat.py](../../../mini-kothok/app/chat.py)-তে `too_many`।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-34 -->

## অনুশীলন: mini ধাপ 8

[mini-kothok README](../../../mini-kothok/README.md)-এর "Try the widget" অংশ অনুসরণ করুন।

- 🟢 নিজের key দিয়ে demo ওয়েবসাইট খুলে চ্যাট করুন। তারপর key-র একটা অক্ষর বদলে ব্রাউজারের console দেখুন।
- 🟡 দ্রুত 21টা প্রশ্ন পাঠান। কোডে সীমাটা খুঁজুন।
- 🔴 mini-র সীমা গোনে প্রতি *connection*-এ। পাতা reload করুন: গোনা আবার শূন্য থেকে! প্রতি widget-এ দ্বিতীয় একটা সীমা যোগ করুন, যেমন মিনিটে 200। Key-টা কোথায় পাঠাতে হবে?

## নিজেকে যাচাই করুন

<details><summary>কেউ পাতার HTML থেকে key কপি করল। সে কী করতে পারে?</summary>

অন্য ওয়েবসাইট থেকে: কিছুই না, Origin মেলে না। নিজের প্রোগ্রাম দিয়ে: rate limit পর্যন্ত প্রশ্ন করতে পারে। সে conversation পড়তে, কিছু বদলাতে বা অন্য দোকান দেখতে পারে না।
</details>

## সারাংশ

Public key widget-এর নাম বলে। অনুমোদিত domain অন্য ওয়েবসাইট থামায়, rate limit প্রোগ্রাম থামায়, আর সরু একটা function tenant খুঁজে দেয়। Widget-কে ভদ্র অতিথি হতে হবে।
