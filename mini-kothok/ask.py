"""Ask questions from the terminal: docker compose exec api python ask.py red-shop "question" ..."""

import asyncio
import json
import sys
import time
import urllib.request

import websockets


async def main(shop: str, questions: list[str]) -> None:
    request = urllib.request.Request(
        "http://127.0.0.1:8000/login", json.dumps({"workspace": shop}).encode(),
        {"content-type": "application/json"},
    )
    cookie = urllib.request.urlopen(request).headers["set-cookie"].split(";")[0]
    async with websockets.connect(
        "ws://127.0.0.1:8000/ws/chat", origin="http://localhost:8100",
        additional_headers={"Cookie": cookie},
    ) as socket:
        for question in questions:
            start, first, reply = time.perf_counter(), None, ""
            await socket.send(json.dumps({"text": question}))
            while (msg := json.loads(await socket.recv()))["type"] == "delta":
                first = first or (time.perf_counter() - start) * 1000
                reply += msg["text"]
            print(f"Q: {question}\nA: {reply}\n   {msg.get('outcome')} {msg.get('sources')}"
                  f" first word: {first or 0:.0f} ms {msg.get('timings')}")


asyncio.run(main(sys.argv[1], sys.argv[2:]))
