# পাঠ 15: Upload আর ফাইল রাখা

**ফিচার:** F2-3 · 🧱 কোড আজই Kothok-এ আছে

## কী

মালিকের ল্যাপটপ থেকে একটা ফাইল কীভাবে নিরাপদে Kothok-এ আসে।

## কেন

Upload করা ফাইল আসে বাইরে থেকে, তাই এটাকে অচেনা মানুষের চিঠির মতো ভাবুন। এটা বিশাল হতে পারে, নষ্ট হতে পারে, `prices.pdf` নামের একটা virus হতে পারে, কিংবা নাম হতে পারে `../../secret`।

## ছবি

```
 File ─► size ≤ 20 MB? ─► real kind? ─► safe name ─► storage ─► row in DB ─► job in queue
            │                 │                        │           │            │
          refuse            refuse                     │     fails? delete  fails? mark
                                                       ▼     the file       "failed"
                                             {workspace}/sources/{id}/{name}
```

## ধাপে ধাপে

**1. আকার।** সীমা 20 MB। সীমা না থাকলে একজনই পুরো memory ভরে ফেলতে পারে।

**2. আসল ধরন।** শেষের `.pdf` শুধু একটা দাবি। ফাইল শুরু হয় **magic bytes** দিয়ে:

| ধরন | আসল চিহ্ন |
|---|---|
| PDF | শুরু হয় `%PDF` দিয়ে |
| DOCX | একটা zip (`PK\x03\x04`), যার ভেতরে আছে `word/document.xml` |
| TXT, MD, CSV | ঠিকঠাক UTF-8 লেখা |

**3. নিরাপদ নাম।** ফোল্ডার আর অদ্ভুত চিহ্ন ফেলে দিন, যাতে `../../x` বাইরে যেতে না পারে।

**4. Storage key।** শুরু হয় workspace id দিয়ে, তাই দুই দোকানেরই `prices.pdf` থাকতে পারে।

**5. জমা রাখার ক্রম।** দুটো সিস্টেমের (storage আর database) কোনো যৌথ transaction নেই। তাই ভাবুন: *এখানে থেমে গেলে কী পড়ে থাকবে?*

| ক্রম | মাঝপথে থামলে |
|---|---|
| আগে সারি, পরে ফাইল | এমন সারি যা কিছুই দেখায় না: user নষ্ট source দেখে |
| **আগে ফাইল, পরে সারি** | এমন ফাইল যা কেউ দেখে না: ক্ষতি নেই, আমরা মুছে দিই |

তারপর job queue-তে যায়। Queue বন্ধ থাকলে source-কে কারণ সহ `failed` চিহ্ন দেওয়া হয়। সারাজীবন অপেক্ষা চলবে না।

## সাধারণ ফোল্ডার নয়, object storage কেন?

SeaweedFS কথা বলে **S3**-তে, cloud storage-এর সাধারণ ভাষায়। পরে Cloudflare R2 বা Amazon-এ যেতে হলে setting বদলাতে হবে, কোড নয় ([ADR-0017](../../../../kothok/docs/03-decisions/adr/0017-s3-storage-seaweedfs.md))।

ফাইল কখনো সবার জন্য খোলা থাকে না। একটা দেখাতে হলে আমরা **signed URL** বানাই: সই আর মেয়াদ সহ একটা link। কয়েক মিনিট পর সেটা অচল।

ছোট একটা ফাঁদ: API storage-কে পায় `seaweedfs:8333`-তে, কিন্তু ব্রাউজারের লাগে `localhost:8333`। সই-এর ভেতরে ঠিকানাটাও থাকে, তাই Kothok-এর দুটো endpoint setting, একটা ভেতরের, একটা বাইরের।

## Kothok-এ কোথায়

[upload.py](../../../../kothok/backend/app/modules/sources/upload.py) (যাচাই) · [storage.py](../../../../kothok/backend/app/core/storage.py) · [service.py](../../../../kothok/backend/app/modules/sources/service.py)-তে `create_upload_source`

## অনুশীলন: lab `uploads`

- 🟢 `size_ok` · 🟡 `real_kind` · 🔴 `storage_key`

```bash
python3 practice/check.py uploads
```

বাড়তি 🔴: আরও তিনটা দুষ্ট ফাইলের নাম লিখে আপনার `storage_key` পরীক্ষা করুন।

## নিজেকে যাচাই করুন

<details><summary>ব্রাউজার তো আকার আগেই দেখে। সার্ভারে আবার কেন?</summary>

আক্রমণকারী আমাদের পাতা ব্যবহার করে না, করে `curl`। ব্রাউজারের যাচাই সৎ মানুষকে সাহায্য করে; সার্ভারের যাচাই আমাদের বাঁচায়।
</details>

## সারাংশ

ফাইলের আকার, নাম বা শেষের অংশ কখনো বিশ্বাস করবেন না। আগে ফাইল, তারপর সারি, তারপর job; আর জেনে রাখুন কোন ধাপে থামলে কী পড়ে থাকে।
