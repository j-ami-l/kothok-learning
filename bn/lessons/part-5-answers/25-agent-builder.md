# পাঠ 25: Agent builder, pack আর version

**ফিচার:** F5 · 🧱 কোড আজই Kothok-এ আছে

## কী

**Agent builder** দিয়ে agent-এর setting বানানো হয়: নাম, কথার ধরন, শুভেচ্ছা, ভাষা, নিয়ম। প্রতিটা বদল নতুন একটা **version** হিসেবে জমা হয়, যা আর কখনো বদলায় না।

## কেন

কাস্টমার অভিযোগ করল "গত মঙ্গলবার আপনাদের bot এটা বলেছে"। তখন আপনাকে ঠিক জানতে হবে মঙ্গলবার কোন setting আর কোন জ্ঞান চালু ছিল।

## ছবি

<!-- viz:25 -->

```
 approved facts ─┐
 vertical pack ──┼─► version 3 (frozen) ─► tests ─► ready ─► LIVE
 owner's style ──┘                           │
                                             └─► needs_fixes

 version 1: retired     version 2: retired ──restore──► live again in one click
```

## ধাপে ধাপে

**1. Vertical pack।** ব্যাংক কখনো কারও ব্যক্তিগত balance নিয়ে কথা বলবে না। ইসলামিক সাইট কখনো ফতোয়া দেবে না। মালিক এই নিয়মগুলো ভুলতে পারে না, কারণ এগুলো vertical-এর সাথেই আসে।

| Pack | কখনো নয় | সরাসরি মানুষের কাছে | Reviewer লাগে |
|---|---|---|---|
| E-commerce | Stock বা ছাড় বানিয়ে বলা | নষ্ট পণ্য, অভিযোগ | না |
| ব্যাংক | Balance, PIN, বিনিয়োগের পরামর্শ | হারানো কার্ড, প্রতারণা | **হ্যাঁ** |
| ইসলামিক | নিজের থেকে হুকুম দেওয়া | ব্যক্তিগত ধর্মীয় প্রশ্ন | **হ্যাঁ** |

**একটাই** engine-এর ওপর অনেকগুলো ছোট নিয়মের ফাইল। চতুর্থ vertical মানে নতুন একটা pack, নতুন প্রোডাক্ট নয়।

**2. সৎ শুভেচ্ছা।** প্রতিটা শুভেচ্ছায় বলতে হবে যে কাস্টমার একজন virtual assistant-এর সাথে কথা বলছে। কোড এটা যাচাই করে ([disclosure.py](../../../../kothok/backend/app/modules/agents/disclosure.py))।

**3. Immutable version।** *Immutable* মানে: বদলানো যায় না। "Edit" আসলে মানে "version 4 বানাও"। Database সাহায্য করে: app role-এর setting-এর column বদলানোর **অধিকার নেই**, শুধু status বদলাতে পারে।

**4. Status-গুলো।**

```
 draft ─► not_ready / needs_fixes ─► ready ─► live ─► retired
                    ▲__ fix = new version       ▲________│ restore
```

**5. চালু version একটাই।** Partial unique index দিয়ে *database* নিজেই দুটো মানে না ([পাঠ 12](../part-3-backend/12-database-migrations.md))। Publish এক transaction-এ দুটো সারি বদলায়: পুরোনোটা হয় `retired`, নতুনটা `live`।

**6. Version নম্বর।** দুজন একসাথে save চাপল। দুজনেই পড়ল "শেষটা 3", আর দুজনেই লিখল 4। Kothok একটা **advisory lock** নেয়: এমন lock যার নাম আমরা দিই ("workspace X-এর নম্বর"), তাই তারা একজনের পর একজন করে।

**7. Audit log।** কে publish করেছে, কখন। এটা *একই transaction-এ* জমা হয়: হয় দুটোই হবে, নয় একটাও না।

## Kothok-এ কোথায়

[verticals/bank.py](../../../../kothok/backend/app/verticals/bank.py) · [agents/service.py](../../../../kothok/backend/app/modules/agents/service.py): `_make_live` · [migration 0005](../../../../kothok/backend/alembic/versions/0005_add_agent_version_audit_log.py) · [test_agents_publish.py](../../../../kothok/backend/tests/test_agents_publish.py) · ডিজাইন: [F05](../../../../kothok/docs/04-design/F05-agent-builder.md)

গল্প: নিয়মগুলো ছিল, কিন্তু কেউ সেগুলো engine-এ পাঠায়নি। আলাদা আলাদা অংশের সব test সবুজ। শুধু **পুরো পথটা** যাচাই করায় ধরা পড়ল (PR 88-তে ঠিক হয়েছে)। এখন নিয়ম ছাড়া engine উত্তর দিতে রাজি হয় না।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-25 -->

## অনুশীলন: mini ধাপ 6

- 🟢 [packs.py](../../../mini-kothok/app/packs.py) পড়ুন। `demo-bank` হয়ে লগইন করুন, কিছু publish করুন, আর জিজ্ঞেস করুন: `আমার কার্ড হারিয়ে গেছে`। মডেলকে জিজ্ঞেসই করা হয় না।
- 🟡 app role হয়ে database-কে ঠকানোর চেষ্টা করুন:

```bash
docker compose exec db psql "postgresql://app:app@127.0.0.1/mini" -c "UPDATE agent_version SET release = 9"
```

  `migrations/0003_fact_release_version.sql`-এর কোন লাইন আপনাকে থামাল?
- 🔴 চতুর্থ একটা vertical যোগ করুন, `clinic`: কখনো রোগ নির্ণয় নয়, জরুরি কিছু হলে মানুষের কাছে, reviewer লাগবে। কোন কোন ফাইল বদলালেন? Engine কি বদলাতে হলো?

## নিজেকে যাচাই করুন

<details><summary>"Restore" এত দ্রুত আর নিরাপদ কেন?</summary>

পুরোনো version, তার setting আর তার knowledge release কখনো বদলায়নি। Restore শুধু "live" চিহ্নটা সরায়।
</details>

## সারাংশ

Agent হলো জমাট বাঁধা একটা version: setting, নিয়ম আর একটা knowledge release। Pack নিয়ম আনে, database version-কে সৎ রাখে, আর audit log মনে রাখে কে কী করেছে।
