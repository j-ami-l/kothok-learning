"""Lessons 10 and 27: wait for many things at once."""

import asyncio
from collections.abc import Awaitable, Callable, Coroutine
from typing import Any


async def run_together(jobs: list[Callable[[], Awaitable[Any]]]) -> list[Any]:
    """Start every job at the same time. Return the results in the same order.

    Three jobs of 0.05 s must take about 0.05 s, not 0.15 s.
    """
    return list(await asyncio.gather(*(job() for job in jobs)))


async def with_time_limit(job: Coroutine[Any, Any, Any], seconds: float, fallback: Any) -> Any:
    """Return the job's result, or `fallback` if it is too slow. Kothok's reranker does this."""
    try:
        return await asyncio.wait_for(job, seconds)
    except TimeoutError:
        return fallback


async def first_good(jobs: list[Callable[[], Coroutine[Any, Any, Any]]]) -> Any:
    """Start all jobs together. Return the first result that is not None.

    Cancel the jobs that are still running. A job that fails counts as None.
    Return None if no job has an answer.
    """
    tasks = [asyncio.create_task(job()) for job in jobs]
    try:
        for finished in asyncio.as_completed(tasks):
            try:
                result = await finished
            except Exception:
                continue
            if result is not None:
                return result
        return None
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
