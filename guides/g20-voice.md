# Guide 20: Voice, from sound to a phone-like talk

**For:** you read guides 9 and 12 · **Kind:** sound measured on this laptop with made-up sound, 2026-12-23. The voice program itself is not built in Kothok yet · **Practice:** the voice experiment, lab `voice`

## What

A **voice agent** listens, understands, thinks and speaks. In Kothok the thinking part already exists: it is the same Answer Engine as in chat. This guide explains everything around it: sound, turns, waiting and live connections.

## Why

A chat may take three seconds. In a talk, one second of silence already feels like "Hello? Are you there?". People also interrupt, think in the middle of a sentence, and have a TV in the room. So voice is not "chat with a loudspeaker". It is a problem of **time**.

## Picture

<!-- viz:g20-call -->

| Word | In easy words |
|---|---|
| STT | Speech to text: the ears |
| TTS | Text to speech: the mouth |
| VAD | Voice activity detection: is somebody speaking right now? |
| Turn | One person's time to speak |
| Barge-in | The customer speaks while the agent is speaking |

## Level 1: zero

**1. Sound is a list of numbers.** A microphone measures the air many thousand times a second. Run our experiment in the folder `kothok-learning/experiments`:

```bash
python3 voice/turn.py
```

```
 3.74 s = 59,840 numbers = 120 KB, that is 32 KB per second
 one frame of 20 ms = 320 numbers = 640 bytes
```

16,000 numbers a second, 2 bytes each: 32 KB. A program does not look at single numbers. It takes small pieces of 20 ms, called **frames**.

**2. You can see speech.** For each frame we calculate how loud it is. This is a person who speaks, thinks for a moment, speaks again, and stops:

```
 ▁▁▁▁▁▁▁▅▇▇▅▃▂▄▆▇▆▃▂▄▆▇▆▄▂▃▆▇▇▅▂▃▅▇▇▅▃▂▁▁▁▁▁▅▇▇▅▃▂▄▆▇▆▃▂▄▆▇▆▄▂▃▆▆▁▁▁▁▁▁▁▁▁▁▁▁
         speaks                          thinks      speaks              silent
```

**3. Four machines in a row.** VAD says that somebody speaks. STT makes text. The Answer Engine finds the answer. TTS makes sound. This is called a **cascade**.

**4. Why text in the middle?** Some models hear and speak directly. They are quicker, about 0.5 to 0.8 seconds. But between question and answer there is no text that we could check. Kothok's promise is a verified answer, so the text stays ([ADR-0004](../../kothok/docs/03-decisions/adr/0004-cascaded-voice-pipeline-livekit.md)). A nice side effect: every chat test is also a test for voice.

## Level 2: medium

**5. Where does the time go?** Kothok's plan for one turn:

| Step | Time |
|---|---|
| Be sure that the person has finished (VAD) | 300 ms |
| Last words become text (STT) | 250 ms |
| Our own work: cache, facts, search | 20 to 60 ms |
| First word of the model | 400 ms |
| First sound (TTS) | 200 ms |
| The way through the network | 50 to 80 ms |
| **Together** | **about 1.2 to 1.4 s** |

The goal is 1.5 seconds for half of all answers (NFR-P-01). See the surprise: our own code is the smallest part. **Waiting for silence** costs more than searching.

**6. When has somebody finished?** The program waits for silence. How long? We tried three values on the sound above. The person really stops at 2540 ms:

| Wait for | The program says "finished" at | Good? |
|---|---|---|
| 150 ms | 1640 ms and 2700 ms | It **cut in** while the person was thinking |
| 300 ms | 2840 ms | Right, 0.3 s later |
| 800 ms | 3340 ms | Right, but it feels slow |

There is no perfect number. Too short is rude, too long is slow. Kothok starts with 300 ms and wants to tune it with real Bangla recordings.

**7. Do not wait for the whole answer.** As soon as the first sentence is ready, TTS speaks it. Meanwhile the model writes the rest. With played models:

| Way | First sound after |
|---|---|
| Wait for the whole answer | 1328 ms |
| Start with the first sentence | 804 ms |

Longer answers make the first way worse and worse. The second way stays the same. That is why the first sentence should be **short**.

**8. Start before the end.** STT gives guesses while the person is still speaking (*interim* text). Kothok's plan: search already with the guess. When the final text means the same, the search is done. When not, search again. You lose a little work and win time.

**9. Speak like a person.** Text for the eye is not text for the ear:

| In chat | By voice |
|---|---|
| A list of eight products | "We have eight. The cheapest is ..." |
| A link | "I can send you the link in the chat" |
| `60 tk` | "sixty taka" |
| Three paragraphs | One to three sentences |

The shop's special words help on both sides: STT gets them as hints, TTS as a guide for speaking them.

## Level 3: deep

**10. One dot, one strange pause.** Kothok collects words until a sentence ends ([engine.py](../../kothok/backend/app/modules/answer_engine/engine.py), `_SENTENCE_END_RE`). A dot with a space after it looks like the end. While writing this guide we gave it a normal sentence, and found a real mistake:

```
 in      The charge is Tk. 60 inside Dhaka.
 before  "The charge is Tk."   "60 inside Dhaka."
 now     "The charge is Tk. 60 inside Dhaka."
```

The customer would have heard a stop in the middle of the price. The simple repair "never cut after Tk." is wrong too, because people also write the unit last. So the code looks at the **next character**:

| Text | Next character | Cut? |
|---|---|---|
| `Tk. 60` | a digit | No |
| `60 tk. Outside Dhaka` | a letter | Yes |
| `Dr. Karim` | not important | Never |

In chat nobody noticed the mistake, because there the words are not cut into sentences. **Lesson: a new way out needs its own tests**, also when the engine is the same. There is a second detail: a sentence is ready only when the code has seen what comes after the dot. That costs one word of time.

**11. Loud is not the same as speech.** We put a TV in the room (steady noise):

| Limit | Result |
|---|---|
| Fixed number | **Never finished**: the noise is always above the limit |
| Calculated from the noise of the room | It finishes, but also cuts in once |

The quiet ends of words sink into the noise. So real systems do not only measure loudness. They use a small trained model that knows how speech sounds. It needs about a millisecond for each frame and runs on a normal processor.

**12. Barge-in, step by step.** The customer says "No, outside Dhaka!" while the agent speaks. Do four things, in this order:

1. Stop the loudspeaker, and throw away the sound that is waiting to be played.
2. Cancel TTS and the model. Otherwise you pay for words that nobody hears.
3. Write into the history only what the customer has really **heard**.
4. Listen.

But not every sound is an interruption. A door that closes (60 ms) stopped our agent. With the rule "speech must last at least 200 ms" the agent went on. The price: a real interruption is noticed 200 ms later.

**13. The agent hears itself.** Its voice comes out of the loudspeaker and goes back into the microphone. Then it interrupts itself, again and again. The browser can take away this *echo* (`echoCancellation`). Always test with a loudspeaker, not only with headphones.

**14. Why not a WebSocket?** Chat uses one. It is built on TCP, and TCP repeats every lost packet. All later packets wait for it. For text that is right. For live sound it is wrong: a word from half a second ago is worthless.

| | WebSocket (TCP) | WebRTC (mostly UDP) |
|---|---|---|
| A packet is lost | Everybody waits for it | A tiny gap, the sound goes on |
| Echo, noise, packing of sound | You build it | Included in the browser |
| Good for | chat | live sound |

**15. Packets do not arrive evenly.** That is called *jitter*. A small buffer waits a little, so that late packets still come in time. We played a network with an average delay of 15 ms:

| Buffer | Packets too late |
|---|---|
| 0 ms | 100 % |
| 20 ms | 26.7 % |
| 40 ms | 7.0 % |
| 60 ms | 1.9 % |
| 100 ms | 0.1 % |

Every millisecond in the buffer is added to the answer time. So again: time against quality. WebRTC chooses the size by itself and changes it during the call.

**16. LiveKit: rooms and guests.** Browsers rarely talk to our Python program directly. In between stands **LiveKit**, a server for live sound:

```
 browser ──sound──► ┌─ room "call-81" ─┐ ──sound──► voice-agent
 browser ◄──sound── └─────────────────┘ ◄──sound── (our Python program)
```

The agent is only a second guest in the room. That makes later features easy: a human staff member can join the same room.

**17. A ticket for one call.** The browser asks our API. The API checks the widget key and the website, exactly as for chat. Then it signs a **token**: this room, this guest, a few minutes. LiveKit checks the signature. The secret that signs tokens never leaves the server ([lesson 37](../lessons/part-8-customers/37-voice-turns.md)).

**18. How good are the ears?** STT has a number of its own: the **word error rate**. Count wrong, missing and extra words, and divide by the number of words that were really said.

```
 said    ডেলিভারি চার্জ কত টাকা
 heard   ডেলিভারি চার্জ কত ঢাকা        1 wrong of 4 words = 25 %
```

One letter, and "taka" became "Dhaka". So look not only at the number, but at **which** words are wrong. Prices, product names and places matter more than "please". Measure with real phones, accents and street noise ([lesson 29](../lessons/part-7-verification/29-benchmark.md)).

**19. What can fail, and what then?**

| Problem | Plan |
|---|---|
| No microphone, or permission refused | Go on in chat (FR-9.05) |
| STT understood nothing | Ask once more, then offer chat or a human |
| The model is slow | A short prepared sentence: "একটু দেখছি..." |
| The model or TTS fails | A prepared "not sure" sentence and a human |
| The customer forgets to hang up | End the call after a time without speech |

**20. Voice costs per minute.** STT listens all the time, also while nobody speaks. TTS is paid per letter, the model per token. So limit the length of a call and the number of calls at the same time. And load the big LiveKit code only after the click on "Call" ([lesson 35](../lessons/part-8-customers/35-bundle-size.md)).

## In Kothok

- Already there: the contracts `STT` and `TTS` in [base.py](../../kothok/backend/app/providers/base.py), fakes for tests in [fakes.py](../../kothok/backend/app/providers/fakes.py), and `channel="voice"` in the engine.
- Still to build (F9): the voice-agent program, LiveKit in Compose, the call button in the widget, and the token.
- The rules: FR-9.01 to FR-9.07 in the [SRS](../../kothok/docs/01-requirements/srs.md).

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g20 -->

## Practice

- 🟢 Save the sound and listen to it. Can you hear the thinking pause?

```bash
python3 voice/turn.py /tmp/sound.wav
```

- 🟢 Lab `voice`: `end_of_turn` and `speakable`. Run it in the folder `kothok-learning`:

```bash
python3 practice/check.py voice
```

- 🟡 In [turn.py](../experiments/voice/turn.py), change the thinking pause from `quiet(240)` to `quiet(350)`. What happens now with the 300 ms rule? What would you tell the team?
- 🟡 In the last part, change the average delay from 15 to 30. How large must the buffer be now, so that less than 2 % are late?
- 🔴 Write a better `speakable`: it must keep `Tk. 60` and `10.5` in one piece. Test it with the sentence from step 10.

## Check yourself

<details><summary>The agent feels slow. You make the search 20 ms quicker. Does it help?</summary>

Nobody will notice. Look at the big parts first: the wait for silence, the last words of STT, the first word of the model.
</details>
<details><summary>Why does the agent need the history of what was heard, not of what was written?</summary>

The model wrote two prices, and the customer interrupted after the first. If the history contains both, the agent believes that the customer knows the second price.
</details>
<details><summary>All chat tests pass. Is voice proved too?</summary>

The facts are: it is the same engine. The rest is not: hearing, turns, pauses, numbers spoken aloud. The `Tk. 60` example shows it.
</details>

## Summary

Voice is a race against silence. Sound becomes frames, frames become turns, turns become text, and the same verified engine answers. Start each step before the last one is finished, stop at once when the customer speaks, and test with real, noisy Bangla.
