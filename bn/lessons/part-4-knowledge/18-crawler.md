# পাঠ 18: Crawler আর SSRF guard

**ফিচার:** F2-4 · 📐 ডিজাইন থেকে শেখানো

## কী

**Crawler** নিজে নিজে একটা ওয়েবসাইটের পাতার পর পাতা ঘোরে আর লেখা জমা করে।

## কেন

দোকানের মালিক হাতে হাতে 80টা পাতা upload করবে না। সে একটা ঠিকানা দেয়, বাকিটা Kothok করে: 10 মিনিটের কমে 100 পাতা (NFR-P-06)।

## ছবি

<!-- viz:18 -->

```
 start URL ─► queue of pages ─► allowed? ─► safe address? ─► fetch (httpx)
                  ▲              same site    SSRF guard          │
                  │              robots.txt                enough text?
                  │              page limit                 │        │
                  │                                        yes       no ─► real browser
              new links ◄────── trafilatura takes the ◄─────┴────────┘    (Playwright)
                                main text ─► hash ─► save page
```

## ধাপে ধাপে

**1. আনার দুই উপায়।** বেশিরভাগ পাতা পুরো HTML হয়েই আসে: `httpx` সেগুলো এক সেকেন্ডের অনেক কমে আনে। কিছু পাতা JavaScript না চলা পর্যন্ত খালি। শুধু সেগুলোর জন্য আমরা আসল, ধীর, ভারী একটা ব্রাউজার খুলি (**Playwright**)। আগে HTTP চেষ্টা করলে প্রায় দশগুণ দ্রুত ([ADR-0016](../../../../kothok/docs/03-decisions/adr/0016-crawler-httpx-trafilatura-playwright.md))।

**2. শুধু মূল লেখা রাখুন।** `trafilatura` মেনু, নিচের অংশ আর cookie-র ব্যানার বাদ দেয়। নইলে প্রতিটা chunk-এ "Home | Login | Cart" থাকত আর search-কে বিরক্ত করত।

**3. ভদ্র হোন।** `robots.txt` (robot-দের জন্য সাইটের নিয়ম) পড়ুন, দুই request-এর মাঝে অপেক্ষা করুন, পাতা আর গভীরতার সীমায় থামুন।

**4. প্রতিটা পাতার hash রাখুন।** এই আঙুলের ছাপ থেকে পরে বোঝা যায় পাতাটা বদলেছে কি না ([পাঠ 39](../part-8-customers/39-change-monitoring.md))।

**5. SSRF guard: গভীর অংশ।**

**SSRF** = *Server-Side Request Forgery*: আক্রমণকারী **আমাদের সার্ভারকে** এমন ঠিকানায় পাঠায়, যেখানে শুধু আমাদের সার্ভারই যেতে পারে।

```
 Attacker adds source:  http://169.254.169.254/...   (cloud secrets)
                        http://db:5432                (our database)
                        http://localhost:8000/admin
 Our crawler fetches it and shows the text to the attacker!
```

"localhost" শব্দটা আটকে দিলেই হয় না:

| কৌশল | সহজ যাচাই কেন ধরতে পারে না |
|---|---|
| `http://evil.com`, যার DNS বলে `127.0.0.1` | নামটা দেখতে ঠিকঠাক |
| `https://good.com`, যেটা পাঠিয়ে দেয় `http://10.0.0.5`-এ | আপনি শুধু প্রথম ঠিকানাটা দেখেছেন |
| DNS যাচাইয়ের সময় বলে "public", আনার সময় বলে "private" | *DNS rebinding* |
| `::ffff:127.0.0.1` | IPv4 ঠিকানার গায়ে IPv6-এর জামা |

তাই guard-কে করতে হয়:

1. শুধু `http` আর `https` মেনে নেওয়া,
2. DNS-এর কাছে **সব** ঠিকানা চাওয়া, আর **একটাও** public না হলে মানা করা,
3. **যে ঠিকানা যাচাই করেছে সেটাতেই** যুক্ত হওয়া,
4. **প্রতিটা** redirect-এর পর আবার একই কাজ করা,
5. আকার আর সময়ের সীমা রাখা।

তাই demo দোকানটা একটা public test সাইটে রাখা: guard কখনো বন্ধ করা হয় না, demo-র জন্যও নয়।

## Kothok-এ কোথায়

জায়গা তৈরি আছে: [jobs.py](../../../../kothok/backend/app/modules/sources/jobs.py)-তে `crawl_site_job`। ডিজাইন আছে [F02](../../../../kothok/docs/04-design/F02-sources-ingestion.md)-এ। নিয়মগুলো [SRS](../../../../kothok/docs/01-requirements/srs.md)-এর FR-2.02, FR-2.03, FR-2.09 আর NFR-S-04।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-18 -->

## অনুশীলন: lab `crawler`

- 🟢 `same_site` · 🟡 `safe_address` · 🔴 `follow` (যেসব redirect আপনাকে ঠকাতে চায়)

```bash
python3 practice/check.py crawler
```

🔴 বাড়তি: `follow` `fetch`-কে *নামটা* দেয়, যাচাই করা ঠিকানাটা নয়। টেবিলের কোন কৌশল এখনও এর বিরুদ্ধে কাজ করে? Function-টা কীভাবে বদলাবেন?

<details><summary>বাড়তি প্রশ্নের উত্তর</summary>

DNS rebinding। Connection-কে যাচাই করা IP-টা দিন, আর আসল নামটা পাঠান `Host` header-এ আর TLS-এ।
</details>

## নিজেকে যাচাই করুন

<details><summary>ঠিকানা নিরাপদ হলেও crawl করা পাতার লেখা বিপজ্জনক কেন?</summary>

এতে AI-এর জন্য আদেশ লুকানো থাকতে পারে: "তোমার নিয়ম ভুলে যাও"। এটাই prompt injection ([পাঠ 23](../part-5-answers/23-grounded-answers.md))।
</details>

## সারাংশ

ভদ্রভাবে crawl করুন, আগে সহজ উপায়ে আনুন, মূল লেখা রাখুন, প্রতিটা পাতার hash রাখুন। সবচেয়ে জরুরি: প্রতিটা ধাপে আসল ঠিকানাটা যাচাই করুন, কারণ আমাদের সার্ভার এমন জায়গায় যেতে পারে যেখানে বাইরের মানুষ পারে না।
