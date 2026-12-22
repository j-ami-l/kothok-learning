"""Time to the first word: docker compose exec api python bench.py"""

import asyncio
import json
import statistics
import time
import urllib.request

import websockets

QUESTION = "ঢাকার ভিতরে ডেলিভারি চার্জ কত?"


def percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    return ordered[round(pct / 100 * (len(ordered) - 1))]


async def first_word(socket: websockets.ClientConnection, question: str) -> tuple[float, str]:
    start, first = time.perf_counter(), 0.0
    await socket.send(json.dumps({"text": question}))
    while (msg := json.loads(await socket.recv()))["type"] == "delta":
        first = first or (time.perf_counter() - start) * 1000
    return first, msg.get("outcome", "error")


async def main() -> None:
    request = urllib.request.Request(
        "http://127.0.0.1:8000/login", b'{"workspace": "red-shop"}', {"content-type": "application/json"}
    )
    cookie = urllib.request.urlopen(request).headers["set-cookie"].split(";")[0]
    async with websockets.connect("ws://127.0.0.1:8000/ws/chat", origin="http://localhost:8100",
                                  additional_headers={"Cookie": cookie}) as socket:
        await first_word(socket, QUESTION)  # warm up
        groups = {
            # A new number each time, so the cache never helps
            "asks the model": [f"{QUESTION} {time.time_ns()}{i}" for i in range(20)],
            "from the cache": [QUESTION] * 100,
        }
        for name, questions in groups.items():
            results = [await first_word(socket, q) for q in questions]
            times = [t for t, _ in results]
            print(f"{name}: p50 {statistics.median(times):.1f} ms, p95 {percentile(times, 95):.1f} ms,"
                  f" outcomes {sorted({o for _, o in results})}")


asyncio.run(main())
