# পাঠ 38: Conversation আর মানুষের কাছে পাঠানো

**ফিচার:** F10 · 📐 ডিজাইন থেকে শেখানো

## কী

উত্তরের পর তিনটা কাজ বাকি থাকে: কথোপকথন **জমা রাখা**, দরকার হলে **মানুষ ডাকা**, আর agent যা জানত না তা **জড়ো করা**।

## কেন

```
 "I'm not sure" ─► saved as an unanswered question ─► owner writes the answer
        ▲                                                       │
        └──────── next customer gets a real answer ◄── approved fact
```

কোনো মডেল না শিখিয়েই এই চক্র agent-কে প্রতি সপ্তাহে আরও ভালো করে।

## ছবি

<!-- viz:38 -->

```
 question ─► answer ─► customer                       (nobody waits for saving)
                 └───► message row: text, outcome, sources, channel, language
                              │
        ┌─────────────────────┼───────────────────────┐
        ▼                     ▼                       ▼
   transcripts        handoff ticket            unanswered list
                      open ► in progress ► closed
                      + email to staff
```

## ধাপে ধাপে

**1. উত্তরের পরে জমা করুন।** Database-এ লিখতে কয়েক millisecond লাগে, কিন্তু কাস্টমার কেন তার জন্য অপেক্ষা করবে? আগে stream, তারপর জমা।

**2. প্রতিটা বার্তার outcome**: `grounded`, `fact_hit`, `cache_hit`, `not_sure`, `handoff`। এই একটা শব্দ থেকেই সব পরিসংখ্যান আসে।

**3. কখন মানুষ ডাকবেন:**

| কারণ | উদাহরণ |
|---|---|
| কাস্টমার নিজে চায় | "মানুষের সাথে কথা বলতে চাই" |
| Pack-এর সংবেদনশীল বিষয় | হারানো কার্ড, ফতোয়া |
| বারবার "নিশ্চিত নই" | পরপর দুবার |
| বিরক্তি | "এটা কোনো কাজেরই না!!" |

প্রথম দুটোর জন্য মডেল লাগে না: একটা নিয়মই দ্রুত আর নিরাপদ।

**4. শুধু যা দরকার তা-ই নিন**: নাম, ফোন, সমস্যা। তারপর একটা **ticket** বানান আর email পাঠান। কাস্টমার শোনে সৎ একটা বাক্য: "কেউ আপনার সাথে যোগাযোগ করবে", কখনো "আপনার সমস্যা মিটে গেছে" নয়।

**5. Ticket-ও একটা state machine**: `open → in progress → closed`, আর কাস্টমার ফিরে এলে `closed → open`। নিয়ম না থাকলে দুজন কর্মী একই ticket-এ কাজ করে, কিংবা কেউ না ছুঁতেই ticket বন্ধ হয়ে যায়।

**6. Email না গেলেও** ticket থাকতেই হবে। তাই: আগে ticket জমা করুন, তারপর এমন job দিয়ে email পাঠান যা আবার চেষ্টা করে।

**7. উত্তর না পাওয়া প্রশ্ন।** একই প্রশ্নগুলো এক করুন, আর সবচেয়ে বেশিবার আসাগুলো আগে দেখান। মালিক উত্তর লেখে, আর সেটা হয় একটা **pending** fact, সাধারণ অনুমোদন, release আর test সহ। সরাসরি চালু agent-এ ঢোকার কোনো ছোট পথ নেই।

**8. গোপনীয়তা।** কথোপকথনে নাম আর ফোন নম্বর থাকে। RLS, log-এ কোনো ব্যক্তিগত তথ্য নয়, আর একটা সময় পরে মুছে ফেলা।

## Kothok-এ কোথায়

Task F10-1 থেকে F10-3; [SRS](../../../../kothok/docs/01-requirements/srs.md)-এ FR-10.01 থেকে FR-10.07। যে চ্যাট socket বার্তা জমা করবে: [ws.py](../../../../kothok/backend/app/modules/conversations/ws.py)।

mini-kothok-এ: [chat.py](../../../mini-kothok/app/chat.py)-তে `serve`, আর [main.py](../../../mini-kothok/app/main.py)-তে `inbox`।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-38 -->

## অনুশীলন: lab `handoff` আর mini ধাপ 8

- 🟢 `needs_handoff` · 🟡 `move_ticket` · 🔴 `top_unanswered`

```bash
python3 practice/check.py handoff
```

- 🟢 Demo widget-এ এমন দুটো জিনিস জিজ্ঞেস করুন যা দোকান জানে না। যোগাযোগের form আসবে। বানানো একটা নাম দিয়ে পূরণ করুন, তারপর <http://localhost:8100/inbox> খুলুন।
- 🔴 আপনার `move_ticket` নিয়ম দিয়ে mini-kothok-এ `POST /handoffs/{id}/status` যোগ করুন। দুজন কর্মী একই সেকেন্ডে "in progress" চাপল। *Database* কীভাবে শুধু একজনকে জেতাতে পারে?

<details><summary>ইঙ্গিত</summary>

`UPDATE handoff SET status = 'in_progress' WHERE id = $1 AND status = 'open' RETURNING id`। দ্বিতীয়জন কোনো সারি পায় না।
</details>

## নিজেকে যাচাই করুন

<details><summary>Test চ্যাট inbox-এ আসে না কেন?</summary>

সেগুলোর channel `test`। নইলে পরীক্ষার প্যাঁচানো প্রশ্নগুলোই হয়ে যেত "কাস্টমারদের সবচেয়ে বেশি করা প্রশ্ন"।
</details>

## সারাংশ

আগে উত্তর, পরে জমা। কখন মানুষ লাগবে সেটা ঠিক করে নিয়ম, ticket নিশ্চিত করে কেউ যেন বাদ না পড়ে, আর উত্তর না পাওয়া প্রশ্ন হয় আগামীকালের fact।
