"""Lessons 10 and 27: wait for many things at once."""

import asyncio
from collections.abc import Awaitable, Callable, Coroutine
from typing import Any


async def run_together(jobs: list[Callable[[], Awaitable[Any]]]) -> list[Any]:
    """Start every job at the same time. Return the results in the same order.

    Three jobs of 0.05 s must take about 0.05 s, not 0.15 s.
    """
    raise NotImplementedError


async def with_time_limit(job: Coroutine[Any, Any, Any], seconds: float, fallback: Any) -> Any:
    """Return the job's result, or `fallback` if it is too slow. Kothok's reranker does this."""
    raise NotImplementedError


async def first_good(jobs: list[Callable[[], Coroutine[Any, Any, Any]]]) -> Any:
    """Start all jobs together. Return the first result that is not None.

    Cancel the jobs that are still running. A job that fails counts as None.
    Return None if no job has an answer.
    """
    raise NotImplementedError
