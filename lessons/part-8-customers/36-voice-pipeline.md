# Lesson 36: Voice: from sound to answer to sound

**Feature:** F9-1 · 📐 taught from the design

## What

A customer presses **Call**, speaks Bangla, and hears an answer. Four machines work in a row. This is a **cascaded pipeline**.

## Picture

<!-- viz:36 -->

```
 microphone ─► VAD ─► STT ─────► Answer Engine ─► TTS ─► speaker
               "is     speech     (the SAME one    text to
               someone  to text    as chat!)        speech
               talking?"
              300 ms   250 ms     20-60 + LLM 400   200 ms      + network 50-80
```

| Word | Meaning |
|---|---|
| **VAD** | Voice Activity Detection: speech or silence? |
| **STT** | Speech To Text |
| **TTS** | Text To Speech |
| **WebRTC** | The browser's way to send live sound |
| **LiveKit** | Open-source server that handles WebRTC for us |

## Sound as numbers

A microphone measures the air pressure many thousand times a second. Each measurement is one number, a *sample*. So sound is a long list of numbers.

| Word | Meaning | Usual size |
|---|---|---|
| Sample rate | How many numbers per second | 48,000 in WebRTC, often 16,000 for STT |
| Frame | A small piece of sound that is handled at once | 20 ms |
| Raw sound | 16,000 numbers × 2 bytes | 32 KB for each second |
| Codec (*Opus*) | Packs sound for the journey, a little is lost | about 3 to 6 KB for each second |
| Jitter | Packets do not arrive evenly | a small waiting buffer hides it |

You need the word *frame* in the lab: VAD says "loud" or "quiet" for each frame. With frames of 20 ms, 300 ms of silence are 15 quiet frames.

## Why not one model that hears and speaks?

Such models exist and are quick. But:

- We could not check the text *before* it is spoken.
- We could not test it with the same scenarios as chat.
- For Bangla, we want the best STT and the best TTS, maybe from two companies.

With a cascade, **everything goes through the same verified Answer Engine** ([ADR-0004](../../../kothok/docs/03-decisions/adr/0004-cascaded-voice-pipeline-livekit.md)).

## Step by step: one turn

1. The browser sends sound to **LiveKit** over WebRTC. It uses **UDP**: a lost packet is not sent again. For live sound, old sound is useless; better a tiny crack than a delay.
2. Our `voice-agent` program joins the room like a second caller and receives the sound.
3. STT turns it into text *while* the person speaks (**interim** results).
4. The Answer Engine already starts searching with the interim text.
5. VAD notices silence. The final text is there. Same meaning? Use the search. Different? Search again.
6. The LLM writes. As soon as the **first sentence** is complete, TTS speaks it, while the LLM still writes the second one.
7. The customer hears the start after about 1.2 to 1.4 seconds. The goal is at most 1.5 s for half of all answers (NFR-P-01). The 400 ms in the picture are the model's first *word*. A whole first sentence takes a little longer, so a short first sentence matters.

## Overlap is everything

```
 Wait for each:  [STT][search][LLM writes everything...........][TTS everything]  4 s+
 Overlap:        [STT....]
                     [search]
                          [LLM first sentence][LLM rest......]
                                        [TTS 1][play...][TTS 2]                  1.3 s
```

## Special for voice

- **Vocabulary.** Shop names and products are given to STT as hints and to TTS as pronunciation. That is the "vocabulary" list in F2.
- **Short answers**: 1 to 3 sentences. Nobody wants a read-out web page.
- **Say numbers well**: "৬০ টাকা", not "six zero".
- **Greeting** says it is a virtual assistant.
- **No microphone?** Fall back to chat.
- The engine is **imported**, not called over the network: one hop less.

## In Kothok

Task F9-1, F9-2; FR-9.01 to FR-9.07; NFR-P-01; interfaces `STT` and `TTS` in [base.py](../../../kothok/backend/app/providers/base.py). Voice stream by sentences already exists in [engine.py](../../../kothok/backend/app/modules/answer_engine/engine.py) (`channel="voice"`). Flow: [architecture §7.3](../../../kothok/docs/02-architecture/architecture.md).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-36 -->

## Practice: lab `voice`

- 🟢 `end_of_turn` · 🟡 `speakable`

```bash
python3 practice/check.py voice
```

- 🟡 Use a clock: ask a friend a question by phone. How long until they start to answer? Now you know why 1.5 s matters.
- 🔴 The budget is broken by 300 ms. List three things you would try, in order, and what each one may break. (Look at [lesson 26](../part-6-latency/26-measuring.md).)

## Check yourself

<details><summary>Why does `voice-agent` get the highest CPU priority on the server?</summary>

A late sound is a broken sound. A slow test run is only slow.
</details>

## Summary

Sound becomes text, the same verified engine answers, and text becomes sound. Every stage starts before the one in front of it has finished.

**Go deeper, from zero:** [Guide 20: Voice, from sound to a phone-like talk](../../guides/g20-voice.md)

---

← [35 Bundle size and Shadow DOM](../part-8-customers/35-bundle-size.md) · [Syllabus](../../SYLLABUS.md) · [37 Voice turns, interruptions, tokens](../part-8-customers/37-voice-turns.md) →
