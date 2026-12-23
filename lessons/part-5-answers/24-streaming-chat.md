# Lesson 24: Streaming chat

**Feature:** F0-10, F4-7 · 🧱 the code is in Kothok today

**New to this? First read levels 1 and 2 of:** [Guide 12: Language models and prompts](../../guides/g12-language-models.md)

## What

**Streaming** sends the answer word by word, while the model is still writing.

## Why

A model needs maybe 3 seconds for a full answer, but only 0.4 s for the first word. People feel the *first* word.

```
 No stream:   [....... 3.0 s nothing .......][whole answer]
 Stream:      [0.4 s][Delivery][ in][ Dhaka][ costs][ 60]...
```

## Picture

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

## Step by step

**1. Why WebSocket?** Both sides can talk at any time on one line. The other choice, SSE, only goes from server to browser. Later, a human staff member will join the same chat, and that needs both directions ([ADR-0015](../../../kothok/docs/03-decisions/adr/0015-websocket-chat-transport.md)).

**2. Two channels, two sizes.** Chat gets **words**. Voice gets **sentences**, because speech needs a whole sentence to sound natural.

**3. Check the Origin.** Normal requests have CORS. **WebSockets do not.** Any web page may try to open a socket to our server, and the browser sends cookies along. So the server itself must compare the `Origin` header.

**4. Check the login before accepting.** When the session is not valid, Kothok's code says `close(4401)`. But the line was never accepted, so the browser sees only a refused connection (HTTP 403), not the number 4401. We tested this. To send your own number you must accept first and close then. The workspace comes from the session, **never** from a message: a message can lie.

**5. Read the settings for each question.** A chat can be open for an hour. If the owner publishes a new version meanwhile, the next question should use it.

**6. One mistake must not kill the line.** While building mini-kothok, one wrong SQL column closed the whole chat. The fix: catch the error for *this* answer, write it to the log, tell the user, and keep the line open.

**7. Lines break.** Phones change from Wi-Fi to mobile data. The production widget connects again: after 1 s, 2 s, 4 s, and so on.

## Try it here

<!-- viz:24-stream -->

## In Kothok

[ws.py](../../../kothok/backend/app/modules/conversations/ws.py) · frontend: [chatSocket.ts](../../../kothok/frontend/src/api/chatSocket.ts), [ChatPanel.tsx](../../../kothok/frontend/src/components/ChatPanel.tsx) · [test_chat_ws.py](../../../kothok/backend/tests/test_chat_ws.py)

In Python, a stream is an **async generator**: a function with `yield`.

```python
async def words(text):
    for word in text.split():
        yield word          # give one, pause, continue later
```

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-24 -->

## Practice: mini step 4

- 🟢 Open <http://localhost:8100>, press F12 → Network → WS, and ask a question. Read the messages one by one.
- 🟡 In `compose.yml`, `FAKE_LLM_MS` sets the model's thinking time. Start with `FAKE_LLM_MS=3000 docker compose up -d api` and feel the difference. Then `docker compose up -d api` to go back.
- 🔴 Try to enter from a wrong address:

```bash
docker compose exec api python -c "
import asyncio, websockets
asyncio.run(websockets.connect('ws://127.0.0.1:8000/ws/chat', origin='http://evil.example').__aenter__())"
```

You should see `HTTP 403`. Now find the line in `app/main.py` that did it.

## Check yourself

<details><summary>The customer closes the tab in the middle of an answer. What should happen?</summary>

The model call must be cancelled. Otherwise we pay for words nobody reads.
</details>

## Summary

Stream because people feel the first word. A WebSocket needs its own Origin and login checks. One bad answer must not end the chat.

**Go deeper, from zero:** [Guide 12: Language models and prompts](../../guides/g12-language-models.md)

---

← [23 Grounded answers and "not sure"](../part-5-answers/23-grounded-answers.md) · [Syllabus](../../SYLLABUS.md) · [25 Agent builder, packs and versions](../part-5-answers/25-agent-builder.md) →
