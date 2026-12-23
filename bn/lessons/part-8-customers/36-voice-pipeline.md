# পাঠ 36: Voice: শব্দ থেকে উত্তর, উত্তর থেকে শব্দ

**ফিচার:** F9-1 · 📐 ডিজাইন থেকে শেখানো

## কী

কাস্টমার **Call** চাপে, বাংলায় কথা বলে, আর উত্তর শোনে। চারটা মেশিন পরপর কাজ করে। একে বলে **cascaded pipeline**।

## ছবি

```
 microphone ─► VAD ─► STT ─────► Answer Engine ─► TTS ─► speaker
               "is     speech     (the SAME one    text to
               someone  to text    as chat!)        speech
               talking?"
              300 ms   250 ms     20-60 + LLM 400   200 ms      + network 50-80
```

| শব্দ | মানে |
|---|---|
| **VAD** | Voice Activity Detection: কথা না নীরবতা? |
| **STT** | Speech To Text: কথা থেকে লেখা |
| **TTS** | Text To Speech: লেখা থেকে কথা |
| **WebRTC** | ব্রাউজারের সরাসরি শব্দ পাঠানোর উপায় |
| **LiveKit** | Open-source সার্ভার, যা আমাদের হয়ে WebRTC সামলায় |

## একটাই মডেল নয় কেন, যে শোনে আর বলে?

এমন মডেল আছে, আর সেগুলো দ্রুত। কিন্তু:

- বলার *আগে* আমরা লেখাটা যাচাই করতে পারতাম না।
- চ্যাটের একই scenario দিয়ে পরীক্ষা নিতে পারতাম না।
- বাংলার জন্য আমরা সেরা STT আর সেরা TTS চাই, হয়তো দুই কোম্পানির।

ধাপে ধাপে করলে **সব কিছু একই যাচাই করা Answer Engine দিয়ে যায়** ([ADR-0004](../../../../kothok/docs/03-decisions/adr/0004-cascaded-voice-pipeline-livekit.md))।

## ধাপে ধাপে: একটা পালা

1. ব্রাউজার WebRTC দিয়ে **LiveKit**-এ শব্দ পাঠায়। এটা **UDP** ব্যবহার করে: হারানো packet আবার পাঠানো হয় না। সরাসরি কথায় পুরোনো শব্দ অকেজো; দেরির চেয়ে ছোট একটা খচখচ ভালো।
2. আমাদের `voice-agent` প্রোগ্রাম দ্বিতীয় একজন কলারের মতো room-এ ঢোকে আর শব্দ পায়।
3. মানুষটা কথা বলতে *বলতেই* STT সেটাকে লেখা বানায় (**interim** ফল, মানে মাঝপথের)।
4. Answer Engine মাঝপথের লেখা দিয়েই খোঁজা শুরু করে।
5. VAD নীরবতা টের পায়। শেষ লেখা এসে গেছে। মানে একই? খোঁজা ফলটাই নাও। আলাদা? আবার খোঁজো।
6. LLM লেখে। **প্রথম বাক্য** শেষ হতেই TTS সেটা বলে, আর LLM তখনও দ্বিতীয়টা লিখছে।
7. কাস্টমার প্রায় 1.2 থেকে 1.4 সেকেন্ড পরে শুরুটা শোনে।

## একসাথে চলাটাই সব

```
 Wait for each:  [STT][search][LLM writes everything...........][TTS everything]  4 s+
 Overlap:        [STT....]
                     [search]
                          [LLM first sentence][LLM rest......]
                                        [TTS 1][play...][TTS 2]                  1.3 s
```

## Voice-এর বিশেষ ব্যাপার

- **Vocabulary।** দোকান আর পণ্যের নাম STT-কে দেওয়া হয় ইঙ্গিত হিসেবে, আর TTS-কে উচ্চারণ হিসেবে। F2-এর "vocabulary" তালিকা এটাই।
- **ছোট উত্তর**: 1 থেকে 3 বাক্য। কেউ চায় না তাকে ওয়েব পাতা পড়ে শোনানো হোক।
- **সংখ্যা ঠিকভাবে বলুন**: "৬০ টাকা", "ছয় শূন্য" নয়।
- **শুভেচ্ছা** জানিয়ে দেয় যে এটা virtual assistant।
- **Microphone নেই?** চ্যাটে ফিরে যান।
- Engine-কে **import** করা হয়, network দিয়ে ডাকা হয় না: একটা ধাপ কম।

## Kothok-এ কোথায়

Task F9-1, F9-2; FR-9.01 থেকে FR-9.07; NFR-P-01; [base.py](../../../../kothok/backend/app/providers/base.py)-তে interface `STT` আর `TTS`। বাক্য ধরে voice stream আগে থেকেই আছে [engine.py](../../../../kothok/backend/app/modules/answer_engine/engine.py)-তে (`channel="voice"`)। ধারা: [architecture §7.3](../../../../kothok/docs/02-architecture/architecture.md)।

## অনুশীলন: lab `voice`

- 🟢 `end_of_turn` · 🟡 `speakable`

```bash
python3 practice/check.py voice
```

- 🟡 ঘড়ি নিন: ফোনে একজন বন্ধুকে একটা প্রশ্ন করুন। উত্তর শুরু করতে কতক্ষণ লাগে? এবার বুঝলেন 1.5 s কেন জরুরি।
- 🔴 Budget 300 ms বেশি হয়ে গেছে। যে তিনটা জিনিস চেষ্টা করবেন, ক্রম ধরে লিখুন, আর প্রতিটা কী নষ্ট করতে পারে। ([পাঠ 26](../part-6-latency/26-measuring.md) দেখুন।)

## নিজেকে যাচাই করুন

<details><summary>সার্ভারে `voice-agent` সবচেয়ে বেশি CPU অগ্রাধিকার পায় কেন?</summary>

দেরিতে আসা শব্দ মানে ভাঙা শব্দ। ধীর test শুধুই ধীর।
</details>

## সারাংশ

শব্দ হয় লেখা, একই যাচাই করা engine উত্তর দেয়, আর লেখা হয় শব্দ। প্রতিটা ধাপ শুরু হয় আগেরটা শেষ হওয়ার আগেই।
