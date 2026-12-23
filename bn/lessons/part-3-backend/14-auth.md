# পাঠ 14: সাইন ইন, session, CSRF, ভূমিকা

**ফিচার:** F1 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 3: Kothok যেভাবে FastAPI ব্যবহার করে](../../guides/g03-fastapi-in-kothok.md)

## কী

দুটো আলাদা প্রশ্ন:

- **Authentication**: *আপনি কে?* (Google সাইন ইন, session)
- **Authorization**: *আপনি কি এটা করতে পারেন?* (ভূমিকা)

## কেন

Kothok কোনো password রাখে না। যা আমাদের কাছে নেই, তা চুরিও হবে না। Password, ফোন আর সন্দেহজনক লগইন সামলানো Google এমনিতেই ভালো পারে ([ADR-0018](../../../../kothok/docs/03-decisions/adr/0018-google-oauth-own-session.md))।

## ছবি

<!-- viz:14 -->

```
 Browser                Kothok API                       Google
   │── "sign in" ────────►│                                │
   │◄── go to Google ─────│  + signed "state" cookie       │
   │──────────────────── log in there ────────────────────►│
   │◄──────────── back to Kothok with a one-time code ─────│
   │── code + state ─────►│── code + our secret ──────────►│
   │                      │◄── name, email ────────────────│
   │◄── session cookie ───│  saves only HASH(token)        │
```

একে বলে **OAuth**। Google আমাদের বলে মানুষটা কে। Password আমরা কখনো দেখি না।

## ধাপে ধাপে

**1. State।** একটা এলোমেলো মান, যেটা শুরুতে দিই আর শেষে মিলিয়ে দেখি। এটা না থাকলে আক্রমণকারী *তার* লগইন *আপনার* ব্রাউজারে শেষ করতে পারত।

**2. Session token।** লগইনের পর আমরা একটা লম্বা এলোমেলো লেখা বানাই। ব্রাউজার সেটা cookie-তে রাখে। Database রাখে শুধু তার **SHA-256 hash**, 7 দিনের জন্য।

*Hash হলো একমুখী আঙুলের ছাপ: বানানো সহজ, উল্টো করে ফেরানো অসম্ভব।* কেউ database চুরি করলেও hash দিয়ে লগইন করা যায় না।

**3. Cookie-র চিহ্নগুলো:**

| চিহ্ন | কী থেকে বাঁচায় |
|---|---|
| `HttpOnly` | JavaScript এটা পড়তে পারে না, তাই script দিয়ে চুরি করা যায় না |
| `Secure` | শুধু HTTPS দিয়ে পাঠানো হয় |
| `SameSite=Lax` | অন্য ওয়েবসাইটের POST request-এর সাথে যায় না |

**4. CSRF।** আপনার ব্রাউজার cookie নিজে থেকেই পাঠায়। একটা দুষ্ট পাতা *আপনার cookie দিয়ে* "delete" পাঠানোর চেষ্টা করতে পারে। তাই যে request কিছু বদলায়, তাকে একটা header-ও আনতে হয়:

```
 cookie  kothok_csrf = abc     (sent by the browser itself)
 header  X-CSRF-Token: abc     (only OUR page can read the cookie and copy it)
 equal? ─► allowed
```

**5. ভূমিকা।**

| ভূমিকা | কী পারে |
|---|---|
| Owner | সব কিছু, সদস্যদের ব্যাপারও |
| Staff | Source, conversation, handoff |
| Reviewer | Fact আর ব্যাংক / ইসলামিক version অনুমোদন |

`require_role("owner")` **প্রতিটা** request-এ চলে। ব্রাউজারে বোতাম লুকানো আরামের জন্য, নিরাপত্তার জন্য নয়।

**6. Development লগইন।** ল্যাপটপ আর test-এর জন্য Google ছাড়া একটা ছোট পথ। `APP_ENV=production` হলে এটা বন্ধ।

## JWT নয় কেন?

JWT হলো সই করা একটা টিকিট, যেটা সার্ভার জমা রাখে না। দ্রুত, কিন্তু বাতিল করা যায় না: "sign out" করার পরও মেয়াদ শেষ না হওয়া পর্যন্ত চলে। আমাদের session একটা সারি, মুছে দিলেই সাথে সাথে sign out। দাম: database থেকে ছোট একটা পড়া।

## Kothok-এ কোথায়

[oauth.py](../../../../kothok/backend/app/modules/auth/oauth.py) · [service.py](../../../../kothok/backend/app/modules/auth/service.py): `hash_token`, `verify_csrf`, `require_role` · [test_google_oauth_and_csrf.py](../../../../kothok/backend/tests/test_google_oauth_and_csrf.py)

mini-kothok এর বদলে **সই করা cookie** ব্যবহার করে ([security.py](../../../mini-kothok/app/security.py)): `workspace.signature`। একটা অক্ষর বদলালেই সই মেলে না।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-14 -->

## অনুশীলন: lab `auth`

- 🟢 `token_to_store` · 🟡 `read_signed` · 🔴 `allow` (session, CSRF আর ভূমিকা একসাথে)

```bash
python3 practice/check.py auth
```

তারপর mini-kothok-কে আক্রমণ করুন: red-shop হয়ে লগইন করুন, ব্রাউজারের cookie-র পাতা খুলুন (F12 → Application → Cookies), একটা অক্ষর বদলান। পাতাটা কী বলে?

## নিজেকে যাচাই করুন

<details><summary>`==` নয়, `hmac.compare_digest` কেন?</summary>

`==` প্রথম অমিল অক্ষরেই থেমে যায়। সময়ের ওই সামান্য পার্থক্য থেকে আক্রমণকারী বুঝতে পারে কয়টা অক্ষর মিলেছে।
</details>
<details><summary>ভুল CSRF token-এ 401 না 403?</summary>

403। আমরা জানি আপনি কে, কিন্তু এই request-টা বিশ্বাস করা যাচ্ছে না।
</details>

## সারাংশ

আপনি কে সেটা প্রমাণ করে Google। আমরা রাখি hash করা, বাতিলযোগ্য একটা session, সুরক্ষিত cookie-তে। যে request কিছু বদলায় তার দ্বিতীয় প্রমাণ লাগে (CSRF), আর ভূমিকা সার্ভার প্রতিবার দেখে।

**শূন্য থেকে গভীরে:** [গাইড 3: Kothok যেভাবে FastAPI ব্যবহার করে](../../guides/g03-fastapi-in-kothok.md)
