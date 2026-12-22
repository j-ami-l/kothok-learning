import asyncio
import time


async def slow(value, seconds=0.05):
    await asyncio.sleep(seconds)
    return value


def check_run_together(m):
    start = time.perf_counter()
    result = asyncio.run(m.run_together([lambda: slow(1), lambda: slow(2), lambda: slow(3)]))
    assert result == [1, 2, 3], f"got {result}"
    assert time.perf_counter() - start < 0.12, "too slow: the jobs ran one after another"


def check_with_time_limit(m):
    assert asyncio.run(m.with_time_limit(slow("ok", 0.01), 0.5, "plan B")) == "ok"
    assert asyncio.run(m.with_time_limit(slow("late", 0.5), 0.02, "plan B")) == "plan B"


def check_first_good(m):
    cancelled = []

    async def very_slow():
        try:
            await asyncio.sleep(1)
        except asyncio.CancelledError:
            cancelled.append(True)
            raise

    async def broken():
        raise RuntimeError("cache is down")

    start = time.perf_counter()
    jobs = [broken, lambda: slow(None, 0.01), lambda: slow("fact", 0.03), very_slow]
    assert asyncio.run(m.first_good(jobs)) == "fact"
    assert time.perf_counter() - start < 0.5, "do not wait for the slow job"
    assert cancelled, "the slow job must be cancelled"
    assert asyncio.run(m.first_good([broken, lambda: slow(None)])) is None
