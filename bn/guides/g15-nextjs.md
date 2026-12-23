# গাইড 15: Next.js, দুই ভাষা আর Tailwind

**কার জন্য:** আপনি গাইড 14 পড়েছেন · **অনুশীলন:** Kothok-এর dashboard, lab `i18n`

## কী

**Next.js** হলো React-কে ঘিরে একটা framework। এটা যোগ করে ঠিকানা সহ পাতা, সার্ভারে আঁকা, আর ব্রাউজারের জন্য ছোট ফাইল। **next-intl** যোগ করে ভাষা। **Tailwind** যোগ করে সাজ।

## কেন

শুধু React হলো এক বাক্স যন্ত্রাংশ। Routing, bundling, টুকরো টুকরো করে load, আর একটা সার্ভার তবু নিজে বানাতে হতো। Next.js এগুলো করে রেখেছে, আর আপনার হয়ে ভালো কিছু সিদ্ধান্ত নিয়েছে।

## ছবি

<!-- viz:g15-server -->

## ধাপ 1: শূন্য

**1. Folder মানেই ঠিকানা।**

| `src/app`-এর ফাইল | ঠিকানা |
|---|---|
| `[locale]/(public)/page.tsx` | `/bn` |
| `[locale]/(public)/sign-in/page.tsx` | `/bn/sign-in` |
| `[locale]/(dashboard)/sources/page.tsx` | `/bn/sources` |

`[locale]` বদলাতে থাকা অংশ: `bn` বা `en`। গোল bracket-এর `(dashboard)` শুধু একটা দল, ঠিকানায় দেখা যায় না।

**2. `layout.tsx` হলো ফ্রেম।** এক পাতা থেকে আরেক পাতায় গেলেও এটা থাকে। Dashboard-এর মেনু এখানেই, তাই আবার load হয় না।

## ধাপ 2: মাঝারি

**3. Server আর client component।** Next.js-এর সবচেয়ে জরুরি ভাবনা এটাই।

| | Server component (সাধারণ) | Client component |
|---|---|---|
| প্রথম লাইন | কিছু না | `"use client"` |
| চলে | সার্ভারে | প্রথম HTML-এর জন্য সার্ভারে, তারপর ব্রাউজারে |
| পারে | ফাইল পড়তে, গোপন কথা রাখতে | click, `useState`, `useEffect` |
| অতিথির কাছে JavaScript | যায় না | যায় |

Kothok-এর পাতাটা তিন লাইনের একটা server component, আর click করার অংশটা ভেতরে বসায়:

```tsx
export default async function SourcesPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  return <SourcesManager />;      // this one has "use client"
}
```

**4. Hydration.** ব্রাউজার আগে পায় তৈরি HTML: সাথে সাথে পড়া যায়। তারপর JavaScript এসে বোতামগুলো জোড়া দেয়। এটাই *hydration*। মাঝের সময়টায় পাতা তৈরি দেখায়, কিন্তু সাড়া দেয় না ([গভীরে 3](../deep-dives/d3-how-a-page-loads.md))।

**5. দুই ভাষা।** সব লেখা আছে `messages/bn.json` আর `messages/en.json`-এ। কোডে থাকে শুধু একটা নাম:

```tsx
const t = useTranslations("sources");
<h1>{t("title")}</h1>
```

একটা test দুই ফাইল মেলায়, তাই কোনো ভাষায় কোনো লেখা বাদ পড়ে না। Middleware `/`-কে ঠিক ভাষায় পাঠায়।

**6. Tailwind.** সাজ লেখা হয় ছোট class-এর নামে: `rounded-lg bg-primary px-4 py-2`। যেখানে ব্যবহার, সেখানেই সাজ দেখা যায়, আর অব্যবহৃত সাজ পাঠানো হয় না। Function `cn(...)` class জোড়া দেয়, আর দুটোর সংঘর্ষ হলে পরেরটা জেতে: [utils.ts](../../../kothok/frontend/src/lib/utils.ts)।

## ধাপ 3: গভীর

**7. `"use client"` একটা সীমানা, লেবেল নয়।** এই ফাইল যা যা import করে, সেগুলোও ব্রাউজারে যায়। সীমানাটা রাখুন যতটা পারেন **নিচে**: একটা বোতামে, পুরো পাতায় নয়। Kothok-এর dashboard-এর layout দেখুন: `DashboardShell` একটা client component, কিন্তু ভেতরের পাতা তাকে `children` হিসেবে দেওয়া হয়, তাই সেটা তবু server component থাকতে পারে।

**8. গোপন কথা।** শুধু `NEXT_PUBLIC_` দিয়ে শুরু variable ব্রাউজারে পৌঁছায়, আর সেগুলো **সবাই** পড়তে পারে। `NEXT_PUBLIC_API_URL` ঠিক আছে। কোনো key কখনো নয়।

**9. Hydration-এর ভুল।** সার্ভারের প্রথম HTML আর ব্রাউজারের প্রথম আঁকা এক হতে হবে। `new Date().toLocaleTimeString()` আলাদা লেখা দেয়, আর React অভিযোগ করে। এমন মান আঁকুন প্রথম আঁকার পরে, একটা effect-এর ভেতরে।

**10. Dashboard ব্রাউজার থেকে API-কে জিজ্ঞেস করে কেন।** পাতা সার্ভারেও তথ্য আনতে পারত। Kothok ব্রাউজার থেকে আনে, কারণ login cookie-টা API-র, আর পাতাকে এমনিতেই নিজে নিজে নতুন হতে হয়। দাম: আগে HTML, তারপর JavaScript, তারপর তথ্য। সবার জন্য খোলা পাতায় গতি বেশি জরুরি, তাই সেখানে static HTML।

**11. প্রতি পাতার bundle।** Next.js পাতা ধরে JavaScript কাটে, আর মিলের অংশটা ভাগ করে: সবার জন্য 102 KB, প্রতি পাতায় আরও 1.6 থেকে 34 KB। দেখুন [গভীরে 4](../deep-dives/d4-how-bundling-works.md)।

**12. বাংলার জন্য design-এ যত্ন লাগে।** বাংলা অক্ষর লম্বা, ওপরে-নিচে চিহ্ন থাকে। আঁটসাঁট `line-height` সেগুলো কেটে দেয়। Font আসে আমাদের নিজের সার্ভার থেকে (`@fontsource`), তাই অন্য কোনো কোম্পানি অতিথিকে দেখে না, আর যুক্তাক্ষর ঠিক থাকে।

**13. `output: "standalone"`.** তখন build-এ থাকে শুধু চালাতে যা লাগে। পুরো `node_modules` ছাড়া Docker image ছোট হয় ([next.config.ts](../../../kothok/frontend/next.config.ts))।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-g15 -->

## অনুশীলন

- 🟢 কোন ফাইল `/en/settings/members` আঁকে? কিছু চালু না করেই খুঁজুন।
- 🟡 Lab `i18n`: বাদ পড়া লেখা খুঁজুন।

```bash
python3 practice/check.py i18n
```

- 🔴 `frontend/src`-এ `"use client"` দেওয়া সব ফাইল খুঁজুন। কোথাও কি সীমানাটা আরও নিচে নামানো যেত? কতটা বাঁচত? (আগে গভীরে 4-এর আকারগুলো দেখুন।)

## নিজেকে যাচাই করুন

<details><summary>একটা server component-এ click লাগবে। কী করবেন?</summary>

শুধু click করার অংশটা "use client" দেওয়া আলাদা ফাইলে নিন, আর server component-এর ভেতরে ব্যবহার করুন।
</details>
<details><summary>কেউ না দেখলে client component-এ গোপন কিছু রাখা যায়?</summary>

না। এর ভেতরের সব প্রতিটা অতিথির কাছে যায়, আর F12 দিয়ে যে কেউ পড়তে পারে।
</details>

## সারাংশ

Folder মানে ঠিকানা, layout থেকে যায়। Server component কোনো JavaScript পাঠায় না, client component click-এ সাড়া দেয়। Client-এর অংশ ছোট রাখুন, লেখা রাখুন ফাইলে, গোপন কথা সার্ভারে।
