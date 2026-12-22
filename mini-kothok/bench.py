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


async def ask_all(cookie: str, questions: list[str], expected: str) -> list[float]:
    times: list[float] = []
    # A new line for every 10 questions, because one line may ask only 20 per minute
    for start in range(0, len(questions), 10):
        async with websockets.connect("ws://127.0.0.1:8000/ws/chat", origin="http://localhost:8100",
                                      additional_headers={"Cookie": cookie}) as socket:
            for question in questions[start : start + 10]:
                ms, outcome = await first_word(socket, question)
                if outcome != expected:
                    raise SystemExit(f"Stopped: got {outcome!r}, not {expected!r}. The times would mean nothing.")
                times.append(ms)
    return times


async def main() -> None:
    request = urllib.request.Request(
        "http://127.0.0.1:8000/login", b'{"workspace": "red-shop"}', {"content-type": "application/json"}
    )
    cookie = urllib.request.urlopen(request).headers["set-cookie"].split(";")[0]
    # A new number each time, so the cache never helps
    fresh = [f"{QUESTION} {time.time_ns()}{i}" for i in range(21)]
    async with websockets.connect("ws://127.0.0.1:8000/ws/chat", origin="http://localhost:8100",
                                  additional_headers={"Cookie": cookie}) as socket:
        await first_word(socket, QUESTION)  # fills the cache
    for name, questions, expected in (
        ("asks the model", fresh, "grounded"), ("from the cache", [QUESTION] * 100, "cache_hit"),
    ):
        times = (await ask_all(cookie, questions, expected))[1:]  # the first one is a warm-up
        print(f"{name}: p50 {statistics.median(times):.1f} ms, p95 {percentile(times, 95):.1f} ms, n={len(times)}")


asyncio.run(main())
