# Lesson 37: Voice turns, interruptions, tokens

**Feature:** F9-1, F9-2 · 📐 taught from the design

## What

A phone talk has rules: one speaks, one listens, and you may interrupt. This lesson teaches the machine these rules. It also shows how a call is opened safely.

## Why

Slow answers are annoying. But an agent that **cuts you off**, or keeps talking while you say "no, no!", makes people hang up.

## Picture: a state machine

A *state machine* is a list of states, and what each event does in each state.

<!-- viz:37-states -->

```
                user stopped talking
   LISTENING ─────────────────────────► THINKING
      ▲   ▲                                │  │
      │   └────── user speaks again ───────┘  │ first sound is ready
      │           (cancel the answer)         ▼
      └──────────────────────────────────  SPEAKING
          sound finished, or user interrupts
          (barge-in: stop sound + cancel the model)
```

## Step by step

**1. When is the turn over?** VAD sees silence. How long must it be?

| Silence | Effect |
|---|---|
| 150 ms | Quick, but cuts people who think in the middle of a sentence |
| **300 ms** | The start value in our budget |
| 800 ms | Never cuts, but always feels slow |

Bangla speakers may pause in other places than English speakers, so the value must be tuned with real recordings. Measure how often the agent cuts in wrongly.

**2. Barge-in.** The customer speaks while the agent is speaking. Do, at once:

1. stop the sound (also what is already waiting to be played),
2. cancel TTS **and** the LLM,
3. remember only what the customer really **heard**, not the full text,
4. listen.

**3. Not every sound is speech.** A car horn or a TV must not stop the agent. "Hmm" and "accha" are speech, but not an interruption. Asking for a short minimum length of speech helps.

**4. Echo.** The agent's voice comes out of the loudspeaker and into the microphone. Without echo cancelling (the browser has it), the agent interrupts itself.

**5. When it takes longer**, say a short prepared sentence ("একটু দেখছি..."). Silence feels like a broken line.

## Step by step: opening a call safely

```
 widget ── "I want to call", key, Origin ──► api: same checks as chat
 widget ◄── token (one room, one widget, few minutes) ──│
 widget ── token ──► LiveKit ──► room ◄── voice-agent
```

- LiveKit's secret stays in our server. The browser gets only a **short-lived token** for one room.
- The microphone needs **HTTPS** (or `localhost`) and the person's click.
- LiveKit's client code is big. It is loaded only after the click ([lesson 35](../part-8-customers/35-bundle-size.md)).
- Limits: calls at the same time, minutes per call. A forgotten open call costs money.
- Recording (later, P2) only after a consent notice, and deleted after the retention time.

## Many calls, one small server

The goal is 10 chats and 3 calls together (NFR-P-07) on 6 shared CPU cores. The models run elsewhere; our server moves sound, detects speech, and searches.

## In Kothok

FR-9.03, FR-9.05, FR-9.06 in the [SRS](../../../kothok/docs/01-requirements/srs.md); risks R-08 and R-19 in the [risk register](../../../kothok/docs/risk-register.md).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-37 -->

## Practice: lab `voice` 🔴

`next_state`: write the table from the picture as code.

```bash
python3 practice/check.py voice
```

🔴 Extra: the event `audio_done` arrives one moment *after* `user_speaks` stopped the sound. The state is already `listening`. What does your function do? What could happen in a program made of loose `if`s?

## Check yourself

<details><summary>Why remember only what the customer heard?</summary>

The model planned: "60 taka inside, 120 outside". The customer interrupted after "inside". If the history says that everything was spoken, the agent believes the customer knows about 120.
</details>

## Summary

Turn-taking is a small state machine. Interrupting must stop both sound and model. A call opens with a short-lived token, and the big voice code loads only when somebody calls.

**Go deeper, from zero:** [Guide 20: Voice, from sound to a phone-like talk](../../guides/g20-voice.md)

---

← [36 Voice: from sound to answer to sound](../part-8-customers/36-voice-pipeline.md) · [Syllabus](../../SYLLABUS.md) · [38 Conversations and human handoff](../part-8-customers/38-conversations-handoff.md) →
