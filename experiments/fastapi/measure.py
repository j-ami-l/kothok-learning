"""Ask the lab many times at once. Only Python itself is needed: python measure.py [people]"""

import asyncio
import statistics
import sys
import time

HOST, PORT = "127.0.0.1", 8300
PEOPLE = int(sys.argv[1]) if len(sys.argv) > 1 else 100


async def get(path: str) -> float:
    start = time.perf_counter()
    reader, writer = await asyncio.open_connection(HOST, PORT)
    writer.write(f"GET {path} HTTP/1.1\r\nHost: lab\r\nConnection: close\r\n\r\n".encode())
    reply = await reader.read()
    writer.close()
    assert b" 200 " in reply[:20], reply[:200]
    return (time.perf_counter() - start) * 1000


async def main() -> None:
    await asyncio.gather(*(get("/health") for _ in range(20)))  # warm up
    print(f"{PEOPLE} people at the same moment, each needs a 100 ms wait")
    for path in ("/wait/async", "/wait/thread", "/wait/blocking"):
        start = time.perf_counter()
        crowd = asyncio.gather(*(get(path) for _ in range(PEOPLE)))
        await asyncio.sleep(0.02)
        health = await get("/health")  # somebody else, with a tiny question
        times = await crowd
        print(f"{path:16} all done {(time.perf_counter() - start) * 1000:7.0f} ms   "
              f"p50 {statistics.median(times):6.0f} ms   /health meanwhile {health:6.0f} ms")
    for path in ("/health", "/deps/async", "/deps/def", "/list/plain", "/list/model"):
        times = [await get(path) for _ in range(200)]
        print(f"{path:16} one by one, p50 {statistics.median(times):6.1f} ms")


asyncio.run(main())
