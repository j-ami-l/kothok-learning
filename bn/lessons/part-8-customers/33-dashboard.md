# পাঠ 33: Dashboard: Next.js, bn/en, typed client

**ফিচার:** F0-6, F0-8 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 14: শূন্য থেকে TypeScript আর React](../../guides/g14-typescript-react.md)

## কী

**Dashboard** হলো মালিকের কাজের জায়গা: source, fact, agent, test, conversation। এটা বানানো **Next.js** (React-এর একটা framework) আর **TypeScript** (এমন JavaScript যা type যাচাই করে) দিয়ে।

## কেন এই জিনিসগুলো

| জিনিস | কোন সমস্যা মেটায় |
|---|---|
| React | পাতা তৈরি হয় টুকরো ("component") দিয়ে, তথ্য বদলালে সেগুলো আবার আঁকা হয় |
| Next.js | সবার জন্য খোলা পাতা সার্ভার থেকেই তৈরি হয়ে আসে, তাই Google পড়তে পারে |
| TypeScript | `source.titel` ভুলটা user-এর আগেই ধরে |
| Tailwind | Component-এর ভেতরেই ছোট শব্দে style, দূরের কোনো CSS ফাইল নয় |
| next-intl | প্রতিটা লেখা বাংলা **আর** ইংরেজিতে |
| openapi-typescript + openapi-fetch | প্রথমটা API-র বর্ণনা থেকে TypeScript type বানায়, দ্বিতীয়টা প্রতিটা call-এ সেগুলো ব্যবহার করে |

## ছবি: API-র জন্য একটাই সত্য

<!-- viz:33 -->

```
 Python schemas ─► openapi.json ─► schema.d.ts ─► apiClient.GET("/api/v1/sources")
  (Pydantic)        (FastAPI)       (generated)         │
                                                        └─ a wrong path or field = red line in the editor
 CI makes schema.d.ts again. Different from the saved file? ─► red X
```

API-র type কেউ হাতে লেখে না, তাই backend আর frontend চুপচাপ আলাদা হয়ে যেতে পারে না।

## ধাপে ধাপে

**1. Server আর client component।** Next.js-এর component সাধারণত সার্ভারে চলে। ওপরে `"use client"` মানে: এর ব্রাউজার লাগে, কারণ এতে click আর state আছে। প্রথম HTML তবু সার্ভারই আঁকে, তারপর দায়িত্ব নেয় ব্রাউজার ([গাইড 15](../../guides/g15-nextjs.md))। খোলা পাতা সার্ভারের কাজ; dashboard client-এর কাজ।

**2. দুই ভাষা।** ঠিকানাতেই ভাষা থাকে: `/bn/sources`, `/en/sources`। লেখা থাকে message ফাইলে। Component বলে `t("title")`, কখনো `"Sources"` নয়। একটা test দেখে দুই ফাইলে ঠিক একই key আছে কি না। বাংলা অক্ষর লম্বা, তাই নিজের font আর বেশি line height লাগে।

**3. API client** ([client.ts](../../../../kothok/frontend/src/api/client.ts), 40 লাইন, পুরোটা পড়ুন) cookie পাঠায় আর যে request কিছু বদলায় তার সাথে CSRF header জুড়ে দেয়। এক জায়গায়, তাই কেউ ভুলতে পারে না।

**4. অগ্রগতি দেখানো: polling।** পাতাটা প্রতি 3 সেকেন্ডে জিজ্ঞেস করে "শেষ হলো?", শুধু যতক্ষণ কিছু চলছে।

**যে bug এটা শেখায় (PR 89):**

```
 every 3 s:   ask 1 ──────── slow ────────────► "pending"  (arrives last!)
              ask 2 ──► "done"
 page shows:  done ... and then pending again
```

[SourcesManager.tsx](../../../../kothok/frontend/src/components/SourcesManager.tsx)-তে দুটো সমাধান:

- জবাবের জন্য অপেক্ষা করো, **তারপর** পরের 3 সেকেন্ড শুরু করো, তাই request কখনো একটার ওপর আরেকটা পড়ে না;
- প্রতিটা request-কে একটা নম্বর দাও (`listVersion`) আর পুরোনো জবাব বাদ দাও।

**5. সবসময় চারটা অবস্থা।** Loading, তৈরি, খালি, error। যে পাতায় error অবস্থা নেই, খারাপ connection-এ সেটা সাদা পর্দা দেখায়।

**6. নিরাপত্তা এখানে নয়।** Next.js কোনো লগইন যাচাই করে না, কোনো তথ্য ছোঁয় না। সে বোতাম লুকাতে পারে, কিন্তু সিদ্ধান্ত API-র।

সম্পূর্ণ প্রোডাক্টে form-এ থাকবে react-hook-form + zod, টেবিলে TanStack Table, আর সার্ভারের তথ্যে TanStack Query ([ADR-0020](../../../../kothok/docs/03-decisions/adr/0020-nextjs-shadcn-next-intl.md))। এগুলো এখনও `package.json`-এ নেই।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-33 -->

## অনুশীলন: lab `i18n`

- 🟢 `flat_keys` · 🟡 `missing_translations` · 🔴 `shown_list` (polling-এর bug-টা)

```bash
python3 practice/check.py i18n
```

🔴 mini-kothok-এর পাতা ([index.html](../../../mini-kothok/app/static/index.html)) সাধারণ JavaScript। তালিকাগুলো কোথায় load হয় খুঁজুন। ধীর একটা পুরোনো জবাব কি সেখানেও জিততে পারে? একটা version নম্বর দিয়ে ঠিক করুন।

## নিজেকে যাচাই করুন

<details><summary>TypeScript type লেখা তো সহজ, তবু মেশিন দিয়ে বানাই কেন?</summary>

হাতে লেখা type এমন প্রতিশ্রুতি, যা কেউ যাচাই করে না। Backend একটা ঘরের নাম বদলালে সেগুলো মিথ্যা বলে, আর error দেখা দেয় কাস্টমারের কাছে।
</details>

## সারাংশ

Dashboard মানে React-এর টুকরো, মেশিনে বানানো API type, সম্পূর্ণ দুই ভাষা, আর একমাত্র বিচারক backend। Polling করলে পুরোনো জবাবকে কখনো জিততে দেবেন না।

**শূন্য থেকে গভীরে:** [গাইড 14: শূন্য থেকে TypeScript আর React](../../guides/g14-typescript-react.md) · [গাইড 15: Next.js, দুই ভাষা আর Tailwind](../../guides/g15-nextjs.md)
