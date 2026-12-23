# পাঠ 24: চ্যাটে streaming

**ফিচার:** F0-10, F4-7 · 🧱 কোড আজই Kothok-এ আছে

**বিষয়টা নতুন? আগে ধাপ 1 আর 2 পড়ুন:** [গাইড 12: ভাষার মডেল আর prompt](../../guides/g12-language-models.md)

## কী

**Streaming** মানে মডেল লিখতে লিখতেই উত্তরটা শব্দ ধরে ধরে পাঠানো।

## কেন

পুরো উত্তর দিতে মডেলের হয়তো 3 সেকেন্ড লাগে, কিন্তু প্রথম শব্দে লাগে মাত্র 0.4 s। মানুষ অনুভব করে *প্রথম* শব্দটা।

```
 No stream:   [....... 3.0 s nothing .......][whole answer]
 Stream:      [0.4 s][Delivery][ in][ Dhaka][ costs][ 60]...
```

## ছবি

<!-- viz:24 -->

```
 Browser                     api                      Answer Engine
   │── open WebSocket ───────►│ check Origin, session
   │◄─ accepted ──────────────│
   │── {"text": "charge?"} ──►│── stream_answer ─────────►│
   │◄─ word ◄─────────────────│◄─ word ───────────────────│
   │◄─ word ◄─────────────────│◄─ word ───────────────────│
   │◄─ done + sources ────────│
   │── next question ────────►│      (the line stays open)
```

## ধাপে ধাপে

**1. WebSocket কেন?** এক লাইনে দুই পক্ষই যেকোনো সময় কথা বলতে পারে। অন্য উপায় SSE শুধু সার্ভার থেকে ব্রাউজারে যায়। পরে একই চ্যাটে একজন মানুষ কর্মী যোগ দেবে, তখন দুই দিকই লাগবে ([ADR-0015](../../../../kothok/docs/03-decisions/adr/0015-websocket-chat-transport.md))।

**2. দুই পথ, দুই মাপ।** চ্যাট পায় **শব্দ**। Voice পায় **বাক্য**, কারণ স্বাভাবিক শোনাতে পুরো বাক্য লাগে।

**3. Origin যাচাই করুন।** সাধারণ request-এর জন্য CORS আছে। **WebSocket-এর জন্য নেই।** যেকোনো ওয়েব পাতা আমাদের সার্ভারে socket খোলার চেষ্টা করতে পারে, আর ব্রাউজার সাথে cookie-ও পাঠায়। তাই `Origin` header সার্ভারকেই মেলাতে হয়।

**4. গ্রহণ করার আগে লগইন যাচাই করুন।** Session ঠিক না হলে Kothok-এর কোড বলে `close(4401)`। কিন্তু লাইনটা তখনও গ্রহণই করা হয়নি, তাই ব্রাউজার দেখে শুধু ফিরিয়ে দেওয়া connection (HTTP 403), 4401 নম্বরটা নয়। আমরা এটা পরীক্ষা করে দেখেছি। নিজের নম্বর পাঠাতে হলে আগে গ্রহণ করে তারপর বন্ধ করতে হয়। Workspace আসে session থেকে, **কখনো** বার্তা থেকে নয়: বার্তা মিথ্যা বলতে পারে।

**5. প্রতিটা প্রশ্নে setting নতুন করে পড়ুন।** একটা চ্যাট এক ঘণ্টা খোলা থাকতে পারে। এর মধ্যে মালিক নতুন version publish করলে পরের প্রশ্নে সেটাই লাগবে।

**6. একটা ভুলে যেন লাইন না মরে।** mini-kothok বানানোর সময় একটা ভুল SQL column পুরো চ্যাট বন্ধ করে দিয়েছিল। সমাধান: *এই* উত্তরের error-টা ধরুন, log-এ লিখুন, user-কে জানান, আর লাইন খোলা রাখুন।

**7. লাইন কাটে।** ফোন Wi-Fi থেকে মোবাইল ডেটায় যায়। আসল widget আবার যুক্ত হয়: 1 s, 2 s, 4 s পরে, এভাবে।

## এখানেই চেষ্টা করুন

<!-- viz:24-stream -->

## Kothok-এ কোথায়

[ws.py](../../../../kothok/backend/app/modules/conversations/ws.py) · frontend: [chatSocket.ts](../../../../kothok/frontend/src/api/chatSocket.ts), [ChatPanel.tsx](../../../../kothok/frontend/src/components/ChatPanel.tsx) · [test_chat_ws.py](../../../../kothok/backend/tests/test_chat_ws.py)

Python-এ stream হলো একটা **async generator**: `yield` সহ একটা function।

```python
async def words(text):
    for word in text.split():
        yield word          # give one, pause, continue later
```

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-24 -->

## অনুশীলন: mini ধাপ 4

- 🟢 <http://localhost:8100> খুলুন, F12 → Network → WS চাপুন, আর একটা প্রশ্ন করুন। বার্তাগুলো একটা একটা করে পড়ুন।
- 🟡 `compose.yml`-এ `FAKE_LLM_MS` মডেলের ভাবার সময় ঠিক করে। `FAKE_LLM_MS=3000 docker compose up -d api` দিয়ে চালু করে পার্থক্যটা অনুভব করুন। তারপর ফিরতে `docker compose up -d api`।
- 🔴 ভুল ঠিকানা থেকে ঢোকার চেষ্টা করুন:

```bash
docker compose exec api python -c "
import asyncio, websockets
asyncio.run(websockets.connect('ws://127.0.0.1:8000/ws/chat', origin='http://evil.example').__aenter__())"
```

আপনার `HTTP 403` দেখার কথা। এবার `app/main.py`-তে যে লাইন এটা করেছে সেটা খুঁজুন।

## নিজেকে যাচাই করুন

<details><summary>উত্তরের মাঝখানে কাস্টমার tab বন্ধ করে দিল। কী হওয়া উচিত?</summary>

মডেলের call বাতিল করতে হবে। নইলে এমন শব্দের জন্য টাকা দিচ্ছি যা কেউ পড়বে না।
</details>

## সারাংশ

Stream করুন, কারণ মানুষ প্রথম শব্দটাই অনুভব করে। WebSocket-এর নিজের Origin আর লগইন যাচাই লাগে। একটা খারাপ উত্তরে যেন চ্যাট শেষ না হয়।

**শূন্য থেকে গভীরে:** [গাইড 12: ভাষার মডেল আর prompt](../../guides/g12-language-models.md)
